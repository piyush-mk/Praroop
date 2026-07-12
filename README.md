# Praroop
## From Data Room to Draft

Praroop is an evidence-first SME IPO preparation workspace that turns scattered company records into structured, validated, source-linked, and reviewer-ready offer-document drafts.

## Problem

SME IPO preparation begins with company information scattered across financial statements, incorporation records, capital tables, loan agreements, licenses, litigation records, and material contracts. Merchant bankers, legal counsel, chartered accountants, company secretaries, and issuer teams spend significant time:

- Collecting and organizing documents
- Asking repeated follow-up questions
- Extracting facts manually
- Reconciling figures across files
- Checking completeness
- Mapping evidence to disclosure requirements
- Drafting and redrafting offer-document sections
- Maintaining version history
- Validating every material statement

This early-stage friction creates cost, delay, and repeated intermediary dependence before the actual IPO process even begins.

## Solution

Praroop ingests company records, structures facts with complete source provenance, maps information to disclosure requirements, detects missing and conflicting information, and supports evidence-backed drafting:

- **Secure Intake:** Upload financial statements, statutory records, shareholding documents, loan agreements, licenses, litigation records, and other company files.
- **Structured Extraction:** Facts are extracted from documents with document, page, and confidence metadata.
- **Cross-Document Reconciliation:** Automatic detection of inconsistencies across documents.
- **Regulatory Mapping:** Facts are matched to applicable SEBI ICDR, NSE Emerge, and BSE SME disclosure requirements.
- **Gap Detection:** Identifies missing information and flags unsupported claims.
- **Evidence-Backed Drafting:** Generates source-linked draft sections with complete provenance.
- **Professional Review:** Merchant bankers, legal counsel, and other reviewers can approve and export results.

## Core Principle

> Agents coordinate the workflow.  
> Deterministic validators check the facts.  
> Authorised professionals approve the disclosure.

## Workflow

```
Upload → Extract → Structure → Validate → Resolve Gaps → Draft → Review → Export
```

## Current Repository Scope

This is an **idea-stage starter repository** for the **SEBI Securities Market TechSprint 2026**, submitted under the problem statement "Simplifying IPO Offer Document Preparation for SMEs."

It currently contains:

- **Architecture documentation** with system design and philosophy
- **Product workflow documentation** explaining the eight-stage process
- **Regulatory rule-engine design** notes for SEBI/NSE/BSE requirements
- **Evaluation methodology** for measuring system performance
- **Canonical JSON schemas** for company facts, disclosure requirements, and reconciliation results
- **Sample evidence records** showing realistic input data
- **A working deterministic reconciliation engine** that detects inconsistencies
- **FastAPI application** with health and reconciliation endpoints
- **Automated tests** for the reconciliation engine
- **Sensible Python project structure** with type hints and clear organization

The following components are documented but not yet fully implemented:

- OCR and table extraction pipeline
- Regulatory rules mapping engine
- Agentic orchestration
- Evidence-backed drafting
- Human review workflow
- DOCX export
- Private VPC deployment

## Example

### Input

A reconciliation request comparing revenue across two documents:

```json
{
  "field": "revenue_from_operations",
  "period": "FY2025",
  "observations": [
    {
      "value": "421000000",
      "unit": "INR",
      "source_document": "Audited Financial Statements",
      "page": 34
    },
    {
      "value": "418000000",
      "unit": "INR",
      "source_document": "Business Overview Section",
      "page": 12
    }
  ]
}
```

### Output

```json
{
  "field": "revenue_from_operations",
  "status": "conflict",
  "severity": "high",
  "period": "FY2025",
  "observations": [
    {
      "value": "421000000",
      "source_document": "Audited Financial Statements",
      "page": 34
    },
    {
      "value": "418000000",
      "source_document": "Business Overview Section",
      "page": 12
    }
  ],
  "difference": "3000000",
  "variance_percentage": 0.71,
  "message": "Revenue for FY2025 differs across source documents. Audited Financial Statements reports ₹4.21 Cr vs Business Overview reports ₹4.18 Cr.",
  "recommended_action": "Professional review required to reconcile difference.",
  "requires_professional_review": true
}
```

## Architecture

```
Secure Document Intake
  ↓
Parsing and OCR
  ↓
Structured Fact Extraction
  ↓
Canonical Fact Store
  ├→ Deterministic Reconciliation
  └→ Regulatory Requirement Engine
  ↓
Gap and Inconsistency Queue
  ↓
Controlled Drafting
  ↓
Professional Review
  ↓
DOCX and Evidence Export
```

**Key principle:** LLM agents assist with orchestration and constrained drafting, but deterministic services and professional reviewers remain the source of truth.

## Technology Stack

- **Frontend:** Next.js, TypeScript, Tailwind CSS, shadcn/ui
- **Backend:** Python 3.11+, FastAPI, Pydantic v2, SQLAlchemy
- **Document Processing:** PyMuPDF, Docling, PaddleOCR, Camelot, python-docx, openpyxl
- **Data Layer:** PostgreSQL, S3/MinIO, pgvector, full-text search
- **Validation:** Pandas, Pandera, Python Decimal
- **AI & Orchestration:** LangGraph, sentence-transformers, schema-constrained generation
- **Controlled Drafting:** Jinja2, docxtpl, python-docx
- **Deployment:** Docker, Kubernetes, OAuth2, RBAC, ClamAV

## Roadmap

### Phase 0: Idea Submission (Current)
- Architecture and schemas
- Reconciliation engine
- Evaluation framework

### Phase 1: Prototype
- Document upload and parsing
- Native PDF extraction
- OCR fallback for scanned documents
- Basic fact extraction
- Reconciliation dashboard

### Phase 2: Disclosure Mapping
- Version-aware regulatory rules
- Missing-information workflow
- Evidence matrix generation

### Phase 3: Controlled Drafting
- Selected offer-document sections
- Claim-level provenance
- DOCX export

### Phase 4: Professional Pilot
- Merchant-banker review integration
- CA/CS/legal feedback workflow
- Private deployment options

## Getting Started

### Prerequisites

- Python 3.11+
- pip or uv

### Setup

```bash
# Clone the repository
git clone https://github.com/piyush-mk/Praroop.git
cd Praroop

# Create virtual environment
python -m venv .venv

# On Windows
.venv\Scripts\activate

# On macOS/Linux
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Run the API

```bash
uvicorn backend.app.main:app --reload
```

API will be available at `http://localhost:8000`

View interactive API documentation at `http://localhost:8000/docs`

### Run Tests

```bash
pytest -v
```

## Documentation

- [Architecture](docs/architecture.md) — System design and component responsibilities
- [Product Flow](docs/product-flow.md) — Eight-stage workflow with examples
- [Regulatory Rule Engine](docs/regulatory-rule-engine.md) — SEBI/NSE/BSE requirements design
- [Evaluation Plan](docs/evaluation-plan.md) — Metrics and assessment methodology
- [Security and Governance](docs/security-and-governance.md) — Data handling and controls
- [Roadmap](docs/roadmap.md) — Detailed phase-by-phase plan

## Schemas

JSON schemas for all data models are in `schemas/`:

- `company_fact.schema.json` — Company facts with source provenance
- `disclosure_requirement.schema.json` — Regulatory requirements
- `reconciliation_result.schema.json` — Reconciliation output
- `evidence_reference.schema.json` — Evidence metadata

## Example Data

Sample records are in `examples/`:

- `sample_company_facts.json` — Synthetic company facts
- `sample_disclosure_requirement.json` — Sample requirement
- `sample_reconciliation_request.json` — Reconciliation query
- `sample_reconciliation_result.json` — Reconciliation output

## Disclaimer

**Praroop assists with information collection, validation, reconciliation, and draft preparation. It does not replace merchant bankers, legal counsel, auditors, chartered accountants, company secretaries, exchange review, or regulatory approval.**

Every material statement generated by Praroop must be reviewed and approved by authorised professionals before submission to exchanges or regulators. Praroop is designed to reduce early-stage friction and create a structured starting point—not to make autonomous regulatory decisions or filings.

## Hackathon Context

This project is being submitted to the **SEBI Securities Market TechSprint 2026** under the problem statement **"Simplifying IPO Offer Document Preparation for SMEs."**

## Team

- **Piyush Mohapatra** — BlackRock Inc.
- **Madhuria Rudra** — JPMorgan Chase & Co.

## License

MIT License — see [LICENSE](LICENSE)

## Contributing

This is an idea-stage submission. Contributions are welcome. Please follow the code standards outlined in the repository structure and documentation.

---

**Last Updated:** July 2026  
**Status:** Idea Submission (Phase 0)
