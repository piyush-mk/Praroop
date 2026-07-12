# Product Flow: Eight-Stage Workflow

Praroop follows a structured eight-stage workflow from document collection to reviewer-ready export. Each stage has clear inputs, processing steps, outputs, and human involvement requirements.

## Stage 1: Upload

**Input:**
- Company financial statements (audited, unaudited, trial balances)
- Incorporation and statutory records (Certificate of Incorporation, MOU, AOA, BOA)
- Capital structure documents (cap table, share schedules)
- Shareholding records (shareholding pattern, promoter declarations)
- Loan agreements and debt schedules
- Board and shareholder resolutions
- Licenses and regulatory approvals
- Litigation records and legal notices
- Material contracts and vendor agreements
- Related-party transaction documentation
- Objects-of-issue worksheets
- Promoter and director background documentation

**Processing:**
- File receives UUID identifier
- Metadata captured (filename, size, upload date, uploader)
- File scanned for malware (ClamAV)
- File encrypted and stored in S3/MinIO
- Entry recorded in PostgreSQL with version tracking

**Output:**
- Uploaded document appears in issuers' document library
- Document flagged as ready for parsing
- Status: "Uploaded"

**Human Involvement:**
- Promoter or banker uploads documents
- System auto-scans; no manual review needed

---

## Stage 2: Extract

**Input:**
- Uploaded document files
- Document classification hints (financial statement, cap table, etc.)

**Processing:**
- Parsing layer applies appropriate extraction method:
  - **Native PDF:** PyMuPDF extracts text and layout
  - **Scanned PDF:** PaddleOCR with layout-aware processing
  - **Tables:** Docling + Camelot identify and extract table structures
  - **Excel/DOCX:** openpyxl and python-docx parse structured data
- Text segmented by page and section
- Tables detected with column headers and row values
- Page coordinates captured for every extracted element
- Confidence scores assigned to OCR extractions

**Output:**
- Extracted text records with page references
- Table data with column and row structure
- Numeric values preserved as-is
- Status: "Extracted"

**Human Involvement:**
- Automatic; automated confidence-based flagging for human review

---

## Stage 3: Structure

**Input:**
- Extracted text and tables
- Canonical fact schemas (Pydantic models)
- Document-to-field mapping hints

**Processing:**
- Schema-constrained LLM (guided by Pydantic models) maps extracted text to fact fields
- Financial values normalized:
  - Rupees → Decimal with unit tracking
  - Thousands (₹1,000) → expanded
  - Lakhs (₹1,00,000) → expanded to rupees
  - Crores (₹1,00,00,000) → expanded
- Dates parsed to ISO format (YYYY-MM-DD)
- Entities (company names, people) stored as references
- Reporting periods extracted and normalized
- All facts tagged with:
  - Source document name and ID
  - Page number and bounding box
  - Extraction method (native/ocr/table/manual)
  - Confidence score

**Output:**
- Structured fact records in canonical format
- Every fact traceable to source page
- Status: "Structured"

**Human Involvement:**
- Reviewer spot-checks high-value extractions (revenue, cap table, shareholding)
- Confidence scores below threshold flagged for review

---

## Stage 4: Validate

**Input:**
- Structured facts
- Version-aware rule pack (SEBI ICDR + NSE Emerge + BSE SME rules)

**Processing:**

### Deterministic Reconciliation
Compare facts extracted from multiple documents:
- Revenue across audited financials vs. business section
- Promoter holdings across cap table vs. shareholding statement
- Loan amounts across sanction letter vs. objects-of-issue worksheet
- Company names across different documents
- Accounting periods and reporting dates

Output: Conflict report with severity levels

### Rule Validation
Apply regulatory rules to facts:
- Operating profit threshold (₹1 Cr in 2 of last 3 years)
- OFS cap (cannot exceed 20% of total issue)
- Proceeds use restrictions (no repayment of large shareholder loans)
- Share capital validation
- Related-party transaction identification
- Age and experience thresholds

Output: Pass/fail with rule ID and explanation

### Gap Detection
Identify missing mandatory disclosures:
- Missing audited financials
- Missing capital structure details
- Missing compliance certifications
- Missing licenses for regulated industries

Output: Gap list with severity and remediation steps

**Output:**
- Reconciliation results with conflicts flagged
- Rule validation report (pass/fail per rule)
- Gap list (missing documents/facts)
- Status: "Validated"

**Human Involvement:**
- Reviewer reviews conflicts and decides authoritative version
- Banker confirms outstanding document needs with promoter

---

## Stage 5: Resolve Gaps

**Input:**
- Gap and conflict lists from validation stage
- Open issues from banker/reviewer team

**Processing:**

### Prompting Strategy
LangGraph orchestrates gap resolution:
- Prioritizes gaps by materiality (critical → high → medium → low)
- Generates targeted requests for missing information
- Includes context: which offer-document section needs the fact
- Includes evidence: example from another issuer or precedent

### Follow-up Coordination
- Sends targeted follow-ups to promoter or banker
- Tracks response status
- Re-validates submitted documentation
- Escalates to banker if promoter cannot provide

### Conflict Resolution
- For numeric conflicts below tolerance: auto-reconcile with warning
- For conflicts above tolerance: mark for professional review
- Track which source was accepted as authoritative
- Document reasoning

**Output:**
- Updated fact records with resolved conflicts
- New facts from submitted documents
- Confirmed gaps (cannot be filled)
- Status: "Gaps Resolved" or "Gaps Escalated"

**Human Involvement:**
- Promoter/banker responds to information requests
- CA/lawyer/banker reviews conflicts and approves reconciliation
- Escalation to partnership team if fundamental docs missing

---

## Stage 6: Draft

**Input:**
- Validated and resolved facts
- Offer-document templates (by document type, exchange)
- Regulatory requirement mapping

**Processing:**

### Section Planning
Drafting planner determines which sections can be generated from verified facts:
- **Auto-draft:** Financial performance, capital structure, shareholding, objects of issue
- **Manual-draft:** Business description, risk factors, management discussion
- **Hybrid:** Executive summary combining both

### Generation
For auto-draft sections:
1. Facts passed to Jinja2 template
2. Template generates narrative from facts
3. docxtpl applies styling and formatting
4. Inline comments added showing source facts and evidence

For manual-draft sections:
1. Gap cards created with required facts and evidence
2. Placeholder text inserted
3. Reviewer marked to complete narrative

### Provenance Tracking
Every generated sentence tagged with:
- Source fact ID(s)
- Source document and page
- Rule or requirement that triggered inclusion
- Confidence/certainty level

**Output:**
- DOCX document with sections populated from facts
- Gap cards for sections without sufficient evidence
- Redline-ready for banker/lawyer review
- Status: "Drafted"

**Human Involvement:**
- Banker reviews for tone and completeness
- Lawyer ensures compliance with regulatory wording
- Edits and refines narrative sections

---

## Stage 7: Review

**Input:**
- Generated draft document
- All underlying facts and sources
- Audit trail of extractions and reconciliations

**Processing:**

### Role-Based Review Workflow
Each reviewer can:
- Accept/reject specific sections
- Request changes with inline redlines
- Mark certain facts as accepted/rejected
- Add notes and explanations
- Escalate unresolved issues

**Typical Review Order:**
1. **Chartered Accountant (CA):** Reviews financial sections, numbers, cap table
2. **Company Secretary (CS):** Reviews corporate governance, board composition, resolutions
3. **Legal Counsel:** Reviews disclaimers, risk factors, regulatory language, conflicts
4. **Merchant Banker:** Final review for market positioning and completeness

### Conflict Resolution in Review
- If reviewers disagree on a fact:
  - Discussion thread created in interface
  - Evidence displayed side-by-side
  - Final decision logged with justification
  - Fact marked as "approved" or "escalated"

**Output:**
- Section-by-section approvals
- List of required edits
- Fact-level sign-offs
- Status: "Reviewed" or "Needs Revisions"

**Human Involvement:**
- Entirely human-driven
- Professionals make all final decisions
- System provides evidence and traceability

---

## Stage 8: Export

**Input:**
- Approved sections and facts
- All review decisions and sign-offs
- Complete audit trail

**Processing:**

### Export Packaging
Generates multiple output formats simultaneously:
- **DOCX:** Editable offer document with:
  - Inline comments showing sources
  - Embedded evidence matrix
  - Change tracking enabled for future edits
  - Watermark: "Draft - Not for Filing"
- **JSON:** Machine-readable fact pack:
  - All facts with full schema
  - Reconciliation results
  - Review approvals
  - Complete audit log
- **Evidence Matrix (CSV):** Maps every fact to:
  - Source document
  - Page number
  - Extract method
  - Reviewer approval status
- **Issue Log (PDF):** Summary of:
  - All findings during validation
  - Resolutions and approvals
  - Signed-off by all reviewers

### Version Control
- Every export gets version number (v0.1, v0.2, etc.)
- Previous versions archived
- Diff available between versions
- Export timestamp and exporter tracked

**Output:**
- Ready-to-edit Word document
- Machine-readable JSON
- Audit trail and evidence matrix
- Status: "Exported"

**Human Involvement:**
- Banker downloads and uses for next stage (exchange filing, investor materials)
- If revisions needed, cycle back to Stage 5 or 6

---

## Workflow Diagram

```
Stage 1: Upload
    ↓
Stage 2: Extract
    ↓
Stage 3: Structure
    ↓
Stage 4: Validate (reconciliation + rules + gaps)
    ↓
Stage 5: Resolve Gaps (orchestrated follow-up)
    ↓ (if gaps remain)
    └── Repeat Stage 5 or escalate
    ↓ (when resolved)
Stage 6: Draft (auto-generate + manual components)
    ↓
Stage 7: Review (role-based approvals)
    ↓ (if revisions needed)
    └── Return to Stage 5 or 6
    ↓ (when approved)
Stage 8: Export (DOCX, JSON, matrices, audit trail)
    ↓
Ready for Banker Use
```

---

## Typical Timeline

For a well-organized promoter with complete documentation:

- **Stage 1-2:** 30 minutes (document upload + parsing)
- **Stage 3:** 1-2 hours (fact extraction + validation)
- **Stage 4:** 1 hour (automatic reconciliation + rule checks)
- **Stage 5:** 2-4 hours (gap review and resolution, typically same day)
- **Stage 6:** 2-4 hours (draft generation + banker review)
- **Stage 7:** 4-8 hours (professional review by CA/CS/legal)
- **Stage 8:** 30 minutes (export and delivery)

**Total: 12-24 hours for clean cases**

For complex cases with missing documentation or conflicts, Stages 5-7 may extend to several days.

---

## Re-draft Cycles

After initial review, edits typically trigger:
1. **Minor edits (spelling, formatting):** Stage 8 only
2. **Section rewrites (business description):** Return to Stage 6
3. **New facts discovered (additional shareholder):** Return to Stage 3
4. **Conflicts unresolved:** Return to Stage 5

Each re-draft creates a new version with complete audit trail.

---

**Status:** Phase 0 (Idea Submission)  
**Last Updated:** July 2026
