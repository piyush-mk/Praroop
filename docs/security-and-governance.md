# Security and Governance

Pre-IPO company information is confidential, sensitive, and sometimes market-moving. Praroop is designed to protect this information while maintaining complete auditability and control.

## Data Classification

### Confidentiality Levels

**Tier 1: Highly Confidential**
- Financial statements with specific figures
- Cap table and shareholding records
- Loan agreements and debt schedules
- Related-party transaction details
- Proceeds allocation plans
- Promoter personal financial information

**Tier 2: Confidential**
- Company background and history
- Product/service descriptions
- Customer and vendor names (with concentration)
- Board minutes and resolutions
- Compliance certifications

**Tier 3: Restricted**
- Public filings (MCA, GST, etc.)
- General business descriptions
- Regulatory approvals list (without amounts)

## Encryption Strategy

### At Rest

- **All stored documents:** AES-256 encryption in S3/MinIO
- **Database:** TDE (Transparent Data Encryption) for PostgreSQL
- **Backup:** Encrypted snapshots with separate key management
- **Encryption key:** Stored in AWS KMS or HashiCorp Vault, never in application code

**Key Rotation:**
- Automatic rotation every 90 days
- Old keys retained for decryption of historical data
- Audit log of all key operations

### In Transit

- **HTTPS/TLS 1.3:** All API communications
- **Certificate pinning:** For mobile clients (future)
- **VPN/Private link:** For on-premise deployments
- **Message encryption:** End-to-end for sensitive communications

## Access Control

### Role-Based Access Control (RBAC)

**Role: Issuer Admin**
- Can upload documents
- Can view own issuer's data
- Cannot edit facts or approve drafts
- Cannot export final document

**Role: Banker (Merchant Banker)**
- Can view all uploaded documents
- Can add facts and reconciliations
- Can approve reconciliation resolutions
- Can export draft document
- Can add review comments

**Role: Auditor (Chartered Accountant)**
- Can view financial facts and documents
- Can approve/reject financial facts
- Can flag inconsistencies
- Cannot view non-financial data

**Role: Legal Reviewer (Company Secretary / Lawyer)**
- Can view legal and governance facts
- Can approve/reject corporate facts
- Can review offer-document language
- Cannot view financial numbers (unless needed)

**Role: System Admin**
- Can manage users and roles
- Can view audit logs
- Cannot view issuer data
- Can configure system settings

### Document-Level Access

Every document and fact has:
- Owner (who uploaded/created)
- Allowed viewers (roles that can see it)
- Allowed editors (roles that can modify it)
- Access audit trail (who viewed when)

**Example:**
```json
{
  "document_id": "doc-12345",
  "name": "Audited Financial Statements FY2024",
  "uploaded_by": "promoter@company.com",
  "allowed_viewers": ["banker", "auditor", "admin"],
  "allowed_editors": ["banker"],
  "created_at": "2026-07-01T10:30:00Z",
  "access_log": [
    {"user": "banker1@bank.com", "action": "view", "timestamp": "2026-07-01T11:00:00Z"},
    {"user": "auditor@ca.com", "action": "view", "timestamp": "2026-07-01T11:15:00Z"},
    {"user": "banker1@bank.com", "action": "extract_facts", "timestamp": "2026-07-01T11:30:00Z"}
  ]
}
```

### Authentication

- **OAuth2:** For primary authentication with multiple provider support
- **SAML:** For enterprise SSO (future)
- **MFA:** Multi-factor authentication required for all users
- **Session Management:** 
  - Issuer-side web sessions: 2-hour expiry
  - Banker-side sessions: 8-hour expiry with re-auth for sensitive actions
  - API tokens: 24-hour expiry for service accounts

## Audit Trail

Every action is logged immutably:

### Document Events
```json
{
  "event_id": "evt-98765",
  "timestamp": "2026-07-01T10:30:00Z",
  "event_type": "document_uploaded",
  "actor": "promoter@company.com",
  "actor_role": "issuer_admin",
  "resource": "doc-12345",
  "details": {
    "filename": "FY2024_Audited_FS.pdf",
    "size_bytes": 2048576,
    "checksum_sha256": "abc123..."
  },
  "status": "success"
}
```

### Extraction Events
```json
{
  "event_id": "evt-98766",
  "timestamp": "2026-07-01T11:00:00Z",
  "event_type": "fact_extracted",
  "actor": "system",
  "resource": "fact-54321",
  "details": {
    "field_name": "revenue_from_operations",
    "extracted_value": "4.21 Crore",
    "source_document": "doc-12345",
    "page": 34,
    "extraction_method": "native_pdf",
    "confidence": 0.98
  },
  "status": "success"
}
```

### Review Events
```json
{
  "event_id": "evt-98767",
  "timestamp": "2026-07-01T14:00:00Z",
  "event_type": "fact_reviewed",
  "actor": "auditor@ca.com",
  "actor_role": "auditor",
  "resource": "fact-54321",
  "details": {
    "previous_status": "unreviewed",
    "new_status": "accepted",
    "comment": "Verified against auditor's working papers"
  },
  "status": "success"
}
```

### Approval Events
```json
{
  "event_id": "evt-98768",
  "timestamp": "2026-07-01T16:00:00Z",
  "event_type": "draft_approved",
  "actor": "banker1@bank.com",
  "actor_role": "banker",
  "resource": "doc-draft-123",
  "details": {
    "sections_approved": ["company_background", "financial_performance", "cap_table"],
    "sections_flagged": ["risk_factors"],
    "approved_by_roles": ["banker", "auditor"]
  },
  "status": "success"
}
```

### Export Events
```json
{
  "event_id": "evt-98769",
  "timestamp": "2026-07-01T16:30:00Z",
  "event_type": "document_exported",
  "actor": "banker1@bank.com",
  "actor_role": "banker",
  "resource": "doc-draft-123",
  "details": {
    "export_format": "docx",
    "export_status": "draft",
    "recipient": "banker1@bank.com",
    "export_id": "exp-9999"
  },
  "status": "success"
}
```

### Security & Audit Access
- Audit logs: Retained for 7 years
- Immutable: Written once, never modified
- Signed: Each entry includes HMAC for tampering detection
- Access: Only system admins and authorized auditors can view
- Reporting: Monthly audit reports generated automatically

## File Scanning & Malware Detection

### Upload-Time Scanning

1. **ClamAV Integration:** All uploads scanned against virus definitions
2. **File Type Validation:** Whitelist of allowed formats (PDF, DOCX, XLSX, etc.)
3. **Magic Number Check:** Verify file header matches declared type
4. **Archive Handling:** Scan contents of ZIP/RAR files
5. **Size Limits:** Reject files >100MB to prevent DoS

**Rejection Handling:**
- If file fails scan, upload rejected and error logged
- User notified via email
- Incident escalated if suspicious pattern detected

### Ongoing Monitoring

- Periodic re-scan of stored files
- Alert if previously safe file detected as malicious (updated definitions)
- Automatic quarantine and notification

## Prompt Injection & LLM Safety

### Input Validation

All LLM inputs sanitized:
1. Remove control characters and null bytes
2. Limit input length (prevent prompt injection via length abuse)
3. Escape special characters in schema-constrained prompts
4. Validate input is expected data type (numeric, date, text)

### Schema-Constrained Generation

- **Pydantic validation:** All LLM outputs must conform to strict schemas
- **Type enforcement:** If schema expects Decimal, rejects string
- **Enum validation:** Only allowed values accepted (e.g., "match", "conflict")
- **Range checking:** Percentages between 0-100, dates in valid range

### Output Monitoring

- Generated text scanned for injection patterns (e.g., embedded prompts)
- All LLM outputs logged for future analysis
- Automatic abstention if confidence below threshold

## Model Provider Data Restrictions

### API Usage Restrictions

- **LiteLLM:** Abstraction layer for multiple models
- **Temperature:** Set to 0 (deterministic) or very low (0.1) for legal documents
- **No Training:** Contractual restrictions prevent model providers from training on customer data
- **Model Isolation:** When possible, use private/self-hosted model options

### Sensitive Data Handling

For financial/legal analysis:
1. Minimize data sent to external APIs
2. Send only required facts, not full documents
3. Use local models for sensitive sections when available
4. Implement feature flags to disable external LLM for sensitive fields

**Example:** For sensitive facts, use deterministic extraction instead of LLM:
```python
if fact_type in ["revenue", "shareholding", "loan_amount"]:
    # Use deterministic extraction (regex + validation)
    value = extract_numeric_deterministic(text)
else:
    # Safe to use LLM
    value = extract_with_llm(text)
```

## Cross-Customer Isolation

### Data Isolation

- **Database:** Different PostgreSQL schema per customer (future multi-tenant)
- **S3:** Different bucket prefixes per customer
- **Encryption:** Separate KMS key per customer
- **Network:** Private VPC option for on-premise deployments

### Row-Level Security (RLS)

PostgreSQL policies ensure even if someone gets database access:
```sql
CREATE POLICY issuer_isolation ON company_facts
  USING (issuer_id = current_setting('app.current_issuer'));
```

### Application-Level Isolation

Every query includes:
```python
facts = session.query(CompanyFact) \
    .filter(CompanyFact.issuer_id == current_user.issuer_id) \
    .all()
```

## Human Approval Requirements

No autonomous actions. All material decisions require human approval:

| Action | Approver | Override? |
|--------|----------|-----------|
| Extract fact from document | System → logged | Reviewer can reject |
| Flag reconciliation conflict | System → alert | Reviewer decides |
| Mark issuer eligible | Rule engine → result | Banker/lawyer confirms |
| Approve fact for draft | Reviewer → signed off | Cannot override |
| Generate offer document | System → from approved facts | Banker reviews all text |
| Export for submission | Banker → final release | Audit trail recorded |

## No Autonomous Filing

Praroop explicitly does NOT:
- Submit documents to SEBI, NSE, or BSE
- Make changes without human authorization
- Claim ability to achieve regulatory approval
- Bypass professional review requirements

All outputs marked "DRAFT" until final human sign-off.

## Compliance Certifications (Target)

- **SOC 2 Type II:** Security, availability, integrity, confidentiality, privacy
- **ISO 27001:** Information security management
- **GDPR:** Data protection and privacy (if EU expansion)
- **CCPA:** California privacy rights (if US expansion)
- **PCI DSS:** Payment data (if future payment integration)

## Incident Response

### Classification

- **P1 (Critical):** Data breach, ransomware, service unavailable
- **P2 (High):** Unauthorized access attempt, extraction error
- **P3 (Medium):** Performance degradation, minor security finding
- **P4 (Low):** Non-security bugs, documentation issues

### Response Protocol

1. **Detect:** Monitoring alerts or user report
2. **Triage:** Determine severity and scope
3. **Contain:** Isolate affected systems if needed
4. **Investigate:** Root cause analysis
5. **Remediate:** Fix and verify
6. **Notify:** Affected customers (within 48 hours for breaches)
7. **Document:** Complete incident report
8. **Review:** Process improvement

### Backup & Recovery

- **Frequency:** Continuous replication + daily snapshots
- **RTO:** <4 hours (restore to last clean state)
- **RPO:** <1 hour (maximum data loss)
- **Testing:** Monthly recovery drills
- **Verification:** Restored backups integrity checked

## Deployment Security

### VPC & Network Isolation

- **Private VPC:** All infrastructure in private subnets
- **NAT Gateway:** Outbound internet access only through NAT
- **Security Groups:** Whitelist traffic by source and protocol
- **Network ACLs:** Additional ingress/egress controls

### Container Security

- **Image Scanning:** Scan Docker images for vulnerabilities before deployment
- **Minimal base images:** Alpine or distroless images
- **Secrets management:** No secrets in Dockerfiles or images
- **Runtime isolation:** One container per process type

### API Security

- **Rate limiting:** 100 requests/min per user
- **CORS:** Restrict to known origins
- **CSRF tokens:** Required for state-changing operations
- **SQL injection:** Parameterized queries throughout
- **Input validation:** Strict schema validation on all endpoints

## Privacy Controls

### Data Retention

- **Active data:** Retained during project lifecycle (up to 3 years)
- **Archived data:** Moved to cold storage after project closure
- **Deletion:** Cryptographic erasure + physical destruction certificate
- **Right to deletion:** Upon request, deleted within 30 days

### PII Handling

- **Promoter names:** Encrypted, visible only to authorized reviewers
- **Email addresses:** Separate from core data, encrypted
- **PAN/AADHAR:** Never stored; reference only
- **Phone/address:** Encrypted; audit trail of access

## Regular Audits

- **Internal:** Monthly security review
- **Third-party:** Quarterly penetration testing
- **Compliance:** Annual SOC 2 audit
- **Regulatory:** Ad-hoc by SEBI or exchange if required

---

**Status:** Phase 0 (Idea Submission)  
**Last Updated:** July 2026
