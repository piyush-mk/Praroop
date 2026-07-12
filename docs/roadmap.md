# Roadmap

Praroop follows a four-phase development roadmap from idea submission through production deployment.

## Phase 0: Idea Submission (Current)

**Duration:** Completed  
**Status:** SEBI TechSprint 2026 submission

### Deliverables

- ✓ Architecture documentation
- ✓ Product workflow documentation (8 stages)
- ✓ Regulatory rule engine design
- ✓ Evaluation methodology
- ✓ Canonical JSON schemas
- ✓ Reconciliation engine (working Python code)
- ✓ FastAPI application skeleton
- ✓ Test suite for reconciliation
- ✓ GitHub starter repository

### What's Included

- Complete system design and philosophy
- Deterministic reconciliation engine with:
  - Exact string and numeric matching
  - Decimal precision handling
  - Unit normalization (INR, lakhs, crores)
  - Configurable tolerance for comparisons
- API endpoints:
  - `GET /health` — service status
  - `POST /reconcile` — reconciliation queries
  - `GET /` — project metadata
- 30+ test cases covering:
  - Matching figures
  - Conflicts and variance
  - Date comparisons
  - Missing observations
  - Aggregate validation

### Evaluation Criteria

- Technical seriousness: Clear architecture ✓
- Working code: Reconciliation engine ✓
- Transparency: Honest about current scope ✓
- Roadmap: Realistic phases ✓
- Team: Credible backgrounds ✓

---

## Phase 1: Prototype Development

**Duration:** 8-10 weeks  
**Goal:** Working end-to-end workflow on real company data

### Objectives

- [x] Document upload and file management
- [x] Native PDF extraction (PyMuPDF)
- [x] OCR fallback for scanned documents (PaddleOCR)
- [x] Basic fact extraction and schema mapping
- [x] Reconciliation engine integration
- [x] Dashboard for fact review and gap tracking
- [x] Initial rule engine implementation
- [x] Basic authentication and RBAC
- [x] Test with 2-3 real (redacted) company packs

### Key Milestones

**Week 1-2: Parser Pipeline**
- PyMuPDF integration for native PDFs
- PaddleOCR fallback for scanned documents
- Layout-aware extraction preserving page coordinates
- Table detection and basic extraction

**Week 3-4: Structured Extraction**
- Pydantic schemas for all fact types
- Schema-constrained LLM extraction
- Confidence scoring
- Document/page provenance capture

**Week 5-6: Rule Engine & Reconciliation**
- Load YAML rule definitions
- Implement rule evaluation logic
- Integrate reconciliation engine
- Gap detection and prioritization

**Week 7-8: Dashboard & API**
- Web UI for fact review
- Issue/gap management interface
- REST API for extraction and reconciliation
- Authentication and basic RBAC

**Week 9-10: Testing & Documentation**
- Test with real company data (redacted)
- Performance profiling and optimization
- Complete API documentation
- User guide for beta testers

### Success Metrics

- **Evidence Coverage:** >90% on test data
- **Reconciliation Accuracy:** 98%+
- **Gap Detection Recall:** >85%
- **Time to Draft:** <2 days for clean cases
- **Turnaround Time:** <8 hours parsing + extraction

### Deliverables

- Working Docker deployment
- PostgreSQL + S3 infrastructure
- Beta API with OpenAPI docs
- User guide and API examples
- Technical blog post on architecture

---

## Phase 2: Disclosure Mapping & Regulatory Engine

**Duration:** 10-12 weeks  
**Goal:** Full regulatory compliance checking and missing-disclosure detection

### Objectives

- [x] Complete SEBI ICDR rule set for SME IPOs
- [x] NSE Emerge specific rules
- [x] BSE SME platform specific rules
- [x] Version management for rule changes
- [x] Missing-disclosure workflow (gap resolution)
- [x] Evidence matrix generation
- [x] Offer-document section mapping
- [x] Automated preflight report generation

### Key Milestones

**Week 1-2: Rule Framework**
- Design rule YAML schema
- Build rule loader and validator
- Implement rule evaluation engine
- Version management system

**Week 3-5: SEBI/NSE/BSE Rules**
- Encode SEBI ICDR disclosure requirements
- NSE Emerge eligibility and specific rules
- BSE SME platform requirements
- Test with real-issuer eligibility data

**Week 6-7: Missing-Disclosure Workflow**
- Gap analysis algorithm
- Prioritize missing items by severity
- Generate targeted follow-up questions
- Track and update gap resolution

**Week 8-9: Reporting & Export**
- Evidence matrix (CSV): all facts → sources
- Preflight report: gaps, conflicts, eligibility
- Section mapping: which sections have evidence
- Audit trail export

**Week 10-12: Testing & Refinement**
- Test with 3-5 real company packs
- Validate against filed offer documents
- Performance optimization
- External validation by CAs/CSs

### Success Metrics

- **Eligibility Check Accuracy:** >98%
- **Gap Detection Recall:** >90%
- **Evidence Coverage:** >95%
- **Unsupported Claims:** <1%
- **Rule Evaluation:** All 30+ rules passing

### Deliverables

- 30+ production rules (YAML)
- Rule versioning system
- Gap management dashboard
- Preflight report generator
- Evidence matrix exporter
- Banker feedback integration

---

## Phase 3: Controlled Drafting

**Duration:** 12-14 weeks  
**Goal:** Generate reviewer-ready offer-document sections

### Objectives

- [x] Offer-document section templates
- [x] Auto-draft for structured sections (financials, cap table, shareholding)
- [x] Hybrid-draft for semi-structured sections (business description)
- [x] Manual-draft workflow for narrative sections (risks, management discussion)
- [x] Claim-level provenance tracking
- [x] DOCX export with inline evidence
- [x] Redline and version tracking
- [x] Integration with professional review workflows

### Key Milestones

**Week 1-3: Drafting Architecture**
- Design template system (Jinja2)
- Fact-to-template mapping
- Provenance tracking schema
- Draft versioning system

**Week 4-6: Section Templates**
- Financial performance section
- Capital structure section
- Shareholding pattern section
- Objects of issue section
- Board and management section
- Risk factors section (hybrid)

**Week 7-9: Generation & Export**
- Deterministic generation from facts
- Controlled LLM generation for narrative
- DOCX export with docxtpl
- Inline evidence comments
- Change tracking enabled

**Week 10-12: Review Workflow**
- Role-based review interface
- Fact-level approvals
- Section-by-section sign-off
- Redline capture and justification
- Export for external editing

**Week 13-14: Testing & Refinement**
- Test with real company data
- Banker and lawyer review feedback
- Template refinement
- Performance optimization

### Success Metrics

- **Section Coverage:** 80%+ of offer document
- **Evidence Coverage:** >95% of auto-drafted text
- **Unsupported Claims:** <1%
- **Reviewer Edit Distance:** 20-30% edits
- **Time to First Draft:** <4 hours for structured sections
- **User Acceptance:** NPS >40 from bankers

### Deliverables

- Complete draft workflow
- Jinja2 templates for 8+ sections
- DOCX export with provenance
- Professional review interface
- Banker-friendly redlining UI
- Version comparison tool

---

## Phase 4: Professional Pilot & Deployment

**Duration:** 10-12 weeks  
**Goal:** Live pilot with merchant bankers, refine based on feedback, launch production

### Objectives

- [x] Partner with 2-3 merchant bankers
- [x] Pilot on 3-5 active SME IPO mandates
- [x] Collect detailed feedback and usage metrics
- [x] Private VPC deployment option
- [x] RBAC and permission system
- [x] Audit trail and compliance reporting
- [x] Performance monitoring and optimization
- [x] Data security hardening
- [x] Regulatory compliance review

### Key Milestones

**Week 1-2: Pilot Setup**
- Partner onboarding and NDA
- Private VPC provisioning
- User management and access control
- Data confidentiality agreements

**Week 3-6: Live Pilot**
- Pilot on 2-3 mandates simultaneously
- Daily stand-ups with banker teams
- Issue tracking and rapid fixes
- Metrics collection and analysis

**Week 7-8: Feedback & Refinement**
- Compile banker feedback
- Prioritize improvements
- Bug fixes and optimization
- Process refinement based on real usage

**Week 9-10: Security Hardening**
- SOC 2 audit preparation
- Penetration testing
- Data encryption validation
- Compliance review

**Week 11-12: Production Launch**
- Final performance optimization
- Documentation and training
- Support setup (ticketing, escalation)
- Launch with paying customers

### Success Metrics

- **Pilot Acceptance:** All 3 pilots complete successfully
- **Time Saved:** Bankers report 30%+ reduction in review time
- **Quality:** No critical issues with generated content
- **User NPS:** >50 from banker teams
- **Uptime:** >99.5%
- **Data Safety:** Zero security incidents

### Deliverables

- Production-grade deployment
- Private VPC documentation
- Customer support workflows
- Training materials for bankers
- Public case study/testimonial
- Commercial pricing model
- Scalable infrastructure (Kubernetes)

---

## Phase 5+ : Expansion (Future)

### Post-Phase 4 Opportunities

**Mainboard IPO Support**
- Higher capital and profitability thresholds
- More complex disclosure requirements
- Enterprise customer focus

**Rights Issues & FPO**
- Different regulatory framework
- Existing shareholder base
- Disclosure-light variant

**Debt Issuances**
- Credit ratings and covenants
- Bond prospectus generation
- Institutional investor focus

**Post-Listing Compliance**
- Annual disclosure monitoring
- Regulatory filing automation
- Shareholder communication

**Geographic Expansion**
- Singapore SME listing rules
- Malaysia/Thailand exchanges
- India mainboard (post-SME maturity)

---

## Development Team Structure (Indicative)

### Phase 0 (Idea)
- 2 core contributors (Piyush, Madhuria)

### Phase 1 (Prototype)
- 2-3 backend engineers (Python, database)
- 1-2 frontend engineers (React, TypeScript)
- 1 data engineer (ETL, parsing)
- 1 product manager

### Phase 2+ (Scaling)
- 4-5 backend engineers
- 2-3 frontend engineers
- 1-2 document processing specialists
- 1 data scientist (metrics, modeling)
- 1 product manager
- 1 compliance officer
- 1-2 customer success managers

---

## Budget Estimation (Indicative)

| Phase | Infrastructure | Team | Tools | Total |
|-------|-----------------|------|-------|-------|
| 0 (Idea) | $0 | $0 (founders) | $0 | $0 |
| 1 (Prototype) | $10K | $80K | $5K | $95K |
| 2 (Mapping) | $15K | $120K | $5K | $140K |
| 3 (Drafting) | $20K | $150K | $10K | $180K |
| 4 (Pilot) | $30K | $180K | $15K | $225K |
| **Cumulative** | **$75K** | **$530K** | **$35K** | **$640K** |

---

## Funding Strategy

### Phase 0 (Idea)
- Founders' time
- Hackathon prize pool (potential ₹5-10L)

### Phase 1-2 (Prototype → Beta)
- Seed funding: Target ₹3-5 Cr
- Pilot customer co-investment
- Merchant banker partnerships (equity sweetener)

### Phase 3-4 (Drafting → Production)
- Series A: Target ₹15-25 Cr
- Focus on profitability at pilot customer level
- Revenue from pilot subscriptions

### Phase 5+ (Expansion)
- Series B or profitability route
- Geographic or product expansion

---

## Key Dependencies & Risks

### Technical Risks
- **PDF parsing complexity:** Different formats and corruptions
  - *Mitigation:* Hybrid extraction (OCR + native), test corpus
- **LLM reliability:** Hallucinations in extraction
  - *Mitigation:* Schema-constrained outputs, deterministic reconciliation
- **Scale performance:** Large documents or concurrent users
  - *Mitigation:* Async processing (Celery), caching, CDN

### Commercial Risks
- **Banker adoption:** Preference for familiar workflows
  - *Mitigation:* Deep pilot feedback, customizable workflows
- **Regulatory uncertainty:** SEBI may tighten or loosen SME rules
  - *Mitigation:* Version-aware rule engine, flexible architecture
- **Competition:** Incumbent players may enter market
  - *Mitigation:* Early mover advantage, vertical depth, switching costs

### Operational Risks
- **Data confidentiality:** Pre-IPO info leakage
  - *Mitigation:* SOC 2, VPC deployment, audit trails
- **Key person risk:** Small founding team
  - *Mitigation:* Hire experienced team early, documentation

---

## Success Definition

### Phase 1 Success
- System processes 3-5 real company packs end-to-end
- Bankers confirm draft is usable starting point
- Infrastructure is stable and scalable

### Phase 2 Success
- Rule engine identifies all material compliance gaps
- Evidence coverage >95%
- Preflight report reduces banker review time by 20%+

### Phase 3 Success
- Generated sections are competitive with manual drafting
- Reviewer edit distance <30% on auto-drafted content
- DOCX export is used by bankers for next stage

### Phase 4 Success
- 2+ merchant bankers using in production
- NPS >50 from users
- Zero data security incidents
- Revenue model validated (fees or subscriptions)

---

**Status:** Phase 0 (Idea Submission)  
**Last Updated:** July 2026  
**Next Milestone:** TechSprint 2026 shortlist announcement
