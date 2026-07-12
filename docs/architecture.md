# Praroop Architecture

## System Overview

Praroop follows a layered architecture that separates concerns between document intake, extraction, validation, and drafting. The core principle is that deterministic services validate facts while agents coordinate workflow and authorized professionals make final decisions.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                  Secure Document Intake                      │
│            (Virus scan, Encryption, Versioning)              │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────┐
│                  Parsing Layer                               │
├─────────────────────┬──────────────┬───────────────────────┤
│   Native PDF        │ Table Extract│ OCR (Scanned Docs)    │
│   (PyMuPDF)         │ (Docling)    │ (PaddleOCR)           │
└─────────────────────┴──────────────┴───────┬───────────────┘
                                              │
┌─────────────────────────────────────────────▼───────────────┐
│          Structured Fact Extraction                         │
│  (Schema-constrained LLM with Pydantic models)              │
└────────────┬──────────────────────────────────┬─────────────┘
             │                                  │
    ┌────────▼──────────┐           ┌──────────▼─────────┐
    │  Canonical Fact   │           │ Evidence Reference │
    │  Store            │           │ (Page, Box, Conf)  │
    │  (PostgreSQL)     │           └────────────────────┘
    └────────┬──────────┘
             │
┌────────────▼──────────────────────────────────────────────┐
│              Deterministic Validation Layer               │
├──────────────┬──────────────┬──────────────────┬─────────┤
│ Reconciliation│ Rule Engine │ Entity Resolution│ Gap Det │
│ (Fact Comp)  │ (SEBI/NSE)  │ (Duplicate Ents)│ (Missing)
└──────────────┼──────────────┼──────────────────┼────────┘
               │              │                  │
               └──────────────┼──────────────────┘
                              │
┌─────────────────────────────▼──────────────────────────────┐
│          Issues Queue & Resolution Workflow                │
│    (Gaps, Conflicts, Blockers for Professional Review)     │
└────────────┬────────────────────────────────────┬──────────┘
             │                                    │
    ┌────────▼──────────┐            ┌───────────▼────────┐
    │  Drafting Engine  │            │ Human Review       │
    │  (Jinja2/docxtpl) │            │ Workbench          │
    └────────┬──────────┘            │ (RBAC approval)    │
             │                       └───────────────────┘
             │
┌────────────▼──────────────────────────────────────────────┐
│                Export & Delivery                           │
│  (DOCX, JSON, Evidence Matrix, Audit Trail)               │
└──────────────────────────────────────────────────────────┘
```

## Core Components

### 1. Secure Document Intake

**Responsibilities:**
- Accept file uploads from multiple formats (PDF, DOCX, Excel, etc.)
- Scan files for malware (ClamAV)
- Encrypt files at rest (S3/MinIO with encryption keys)
- Version every file and maintain immutable audit trail
- Associate files with issuer project and IPO mandate

**Implementation:**
- Backend API accepts multipart form uploads
- Files stored with UUID naming
- Metadata stored in PostgreSQL
- Access controlled via role-based permissions

### 2. Parsing Layer

**Responsibilities:**
- Extract text from native PDFs
- Extract layout and tables from documents
- Apply OCR to scanned pages
- Preserve page coordinates and confidence scores
- Handle cross-page table continuations

**Supported Methods:**
- **Native PDF:** PyMuPDF for structured, text-based PDFs
- **Layout-aware:** Docling for complex layouts and table reconstruction
- **OCR:** PaddleOCR for scanned documents
- **Financial Tables:** Camelot for bank-style statements
- **Office Files:** python-docx (DOCX), openpyxl (Excel)

**Output:**
- Structured text blocks with coordinates
- Table data with column headers
- Confidence scores for each extraction method
- Page references for every fact

### 3. Structured Fact Extraction

**Responsibilities:**
- Parse extracted text into canonical fact objects
- Enforce schema using Pydantic models
- Map extracted fields to fact categories
- Preserve document provenance (source, page, confidence)
- Handle numeric normalization (rupees, thousands, crores)

**Fact Categories:**
- Financial (revenue, profit, assets, liabilities)
- Legal (incorporation, licenses, regulatory approvals)
- Corporate (shareholding, board members, cap table)
- Ownership (promoter details, related parties)
- Operational (business description, products, customers)
- Regulatory (compliance status, violations, litigation)

**Output:**
- PostgreSQL fact records with:
  - Field name and category
  - Extracted value with data type
  - Unit (INR, percentage, etc.)
  - Reporting period
  - Source document and page
  - Extraction method and confidence
  - Reviewer status

### 4. Canonical Fact Store

**Responsibilities:**
- Maintain single source of truth for all extracted facts
- Support temporal versioning (as-of dates)
- Enable search across all facts by field, value, or source
- Provide interfaces for reconciliation and drafting engines
- Track reviewer acceptance/rejection

**Storage:**
- PostgreSQL for structured facts
- Full-text search on fact values
- pgvector for semantic search on fact descriptions
- Immutable append-only audit log

### 5. Deterministic Validation Layer

**Components:**

#### Reconciliation Engine
Compares facts extracted from multiple sources and detects inconsistencies.

**Comparison Types:**
- Exact string matching
- Normalized string matching (trim, case-insensitive)
- Numeric equality within tolerance
- Percentage comparison
- Date matching with configurable tolerance
- Reporting period comparison
- Aggregate total validation (sum of parts = total)
- Currency normalization (INR, lakhs, crores)
- Missing value detection

**Output:** Structured reconciliation result with:
- Field name
- Comparison status (match, conflict, missing, needs_review)
- All observed values with sources
- Difference and variance percentage
- Severity (info, low, medium, high, critical)
- Human-readable message
- Recommended action

#### Rule Engine
Validates facts against version-aware SEBI, NSE, and BSE SME IPO requirements.

**Rules Cover:**
- Operating profit eligibility thresholds
- OFS percentage caps
- Proceeds use restrictions
- Share capital and capital structure
- Accounting period validation
- Related-party transaction identification
- Disclosure requirement satisfaction

**Output:** Pass/fail with:
- Rule ID and version
- Applicable regulatory source
- Reason for failure
- Required corrective facts

#### Entity Resolution
Resolves duplicate entities across documents.

**Matches:**
- Company name variations and aliases
- Director/promoter name variations
- Entity identifier matching (CIN, GSTIN, PAN)
- Address normalization

#### Gap Detection
Identifies missing information required for disclosure.

**Workflow:**
1. Map required facts from rule engine
2. Check canonical fact store for presence
3. Assess completeness (required by rule, conditional, optional)
4. Generate gap cards with explanation

### 6. Issues Queue & Resolution

**Types of Issues:**
- **Blockers:** Cannot proceed without resolution (missing critical docs)
- **Warnings:** Should resolve before filing (conflicting numbers)
- **Gaps:** Optional but recommended (supporting schedule missing)
- **Guidance:** Informational (rule reminder)

**Workflow:**
1. Issue prioritized by severity and type
2. Assigned to appropriate reviewer (CA for numbers, lawyer for legal, etc.)
3. Reviewer can:
   - Accept one version as authoritative
   - Request additional documentation
   - Mark as immaterial and explain
   - Schedule for later review

**Tracking:**
- Issue ID, type, severity, status
- Assigned to and by whom
- Created and resolved timestamps
- Reasoning and evidence

### 7. Drafting Engine

**Responsibilities:**
- Generate offer-document sections from verified facts
- Maintain claim-level provenance (fact ↔ source)
- Flag unsupported fields for manual drafting
- Support multiple drafting modes

**Implementation:**
- Jinja2 templates for structured sections
- docxtpl for Word document generation
- Schema-constrained generation for specific fields
- Manual editing workflow for narrative sections

**Output:**
- Editable DOCX document
- Inline comments showing evidence
- Versioned drafts with change tracking
- Export with embedded source matrix

### 8. Professional Review Workbench

**Responsibilities:**
- Present facts, issues, and draft to reviewers
- Support role-based approval workflows
- Track redlines and change justification
- Maintain immutable approval audit trail
- Support concurrent review by multiple experts

**Workflows:**
- **Sequential:** CA → CS → Lawyer → Banker approval
- **Parallel:** Finance/legal review simultaneously
- **Exception:** Escalation for unresolved conflicts

**Output:**
- Approved vs. rejected facts
- Section-level sign-offs
- Change log with justifications
- Ready-for-filing declaration

### 9. Export & Delivery

**Output Formats:**
- **DOCX:** Editable offer document with inline citations
- **JSON:** Machine-readable fact pack with full schema
- **Evidence Matrix:** CSV mapping facts to source pages
- **Issue Log:** Structured report of findings and resolutions
- **Audit Trail:** Complete history of all extractions, reconciliations, and approvals

## Data Models

### Company Fact
```python
@dataclass
class CompanyFact:
    fact_id: str  # UUID
    issuer_id: str
    field_name: str  # e.g., "revenue_from_operations"
    category: str  # financial | legal | corporate | ownership | operational | regulatory
    value: Any  # str | int | Decimal | date | bool | List | Dict
    data_type: str  # string | integer | decimal | date | percentage | currency
    unit: str | None  # "INR" | "percentage" | etc.
    currency: str | None  # "INR" | "USD"
    period_start: date | None
    period_end: date | None
    as_of_date: date | None
    source_document: str  # Document name
    source_document_id: str  # UUID
    page: int | None
    bounding_box: dict | None  # {x, y, width, height}
    extraction_method: str  # native_text | ocr | table | manual | llm
    confidence: float  # 0.0 to 1.0
    review_status: str  # unreviewed | accepted | rejected | needs_review
    reviewer: str | None
    created_at: datetime
    version: int
```

### Reconciliation Result
```python
@dataclass
class ReconciliationResult:
    field_name: str
    status: str  # match | conflict | missing | needs_review
    severity: str  # info | low | medium | high | critical
    observations: List[Observation]  # All values found
    difference: str | None  # For numeric conflicts
    variance_percentage: float | None
    message: str  # Human-readable explanation
    recommended_action: str  # What to do next
    requires_professional_review: bool
    rule_id: str | None  # If triggered by a rule
    created_at: datetime
```

## Security & Governance

### Access Control
- Role-based access (promoter, banker, lawyer, auditor, reviewer)
- Document-level encryption
- User authentication via OAuth2
- API key management for service-to-service

### Audit Trail
- Immutable log of all fact extractions
- All reconciliation runs with parameters
- All reviewer decisions with justification
- All exports with recipient and timestamp

### Data Retention
- Configurable retention policy (per regulation)
- GDPR/data protection compliance
- Archive to cold storage after retention period
- Secure deletion with cryptographic verification

### Secrets & Configuration
- Environment variables for database, S3, external APIs
- No hardcoded credentials in code
- Rotation of database passwords and API keys
- Encryption key management

## Deployment

### Development
- Local PostgreSQL instance
- MinIO S3-compatible storage for files
- FastAPI development server
- Pytest for test suite

### Production
- Managed PostgreSQL (RDS/Cloud SQL)
- S3 for encrypted file storage
- Docker containers with Kubernetes orchestration
- Load balancer for API tier
- Private VPC option for sensitive deployments

### Monitoring
- Application logs (structured JSON)
- API performance metrics
- Document processing metrics
- Error and exception tracking
- Audit log dashboards

## Integration Points

### External Services
- **Malware scanning:** ClamAV or external API
- **AI/LLM:** LiteLLM abstraction for multiple providers
- **Email:** Send notifications and export packages
- **SEBI/Exchange APIs:** Future integration for rule updates

### Interfaces
- **REST API:** For integrations and external systems
- **WebSocket:** For real-time status updates
- **Webhook:** For triggering external workflows
- **GraphQL:** Planned for flexible data queries

## Extensibility

### Adding New Document Types
1. Define parser in parsing layer
2. Create Pydantic schema for extracted fields
3. Add extraction templates
4. Test with sample documents
5. Document new field mappings

### Adding New Validation Rules
1. Define rule in YAML format
2. Implement rule logic in rule engine
3. Add test cases
4. Version the rule set
5. Deploy with release notes

### Adding New Output Formats
1. Define template in Jinja2
2. Create export handler
3. Test with sample data
4. Document export schema
5. Add to export menu

---

**Status:** Phase 0 (Idea Submission)  
**Last Updated:** July 2026
