# Evaluation Plan

Praroop is not evaluated by generic language-model metrics. It is evaluated like a regulated-document system: with discipline around evidence, consistency, abstention, and professional usability.

## Core Evaluation Philosophy

The system should be assessed on:
1. **Evidence Coverage:** Are all statements traceable to source?
2. **Accuracy:** Are numeric facts correct across documents?
3. **Completeness:** Are all required disclosures identified?
4. **Usability:** Can bankers actually use the draft?
5. **Safety:** Does the system correctly refuse to invent?

We explicitly do NOT evaluate on:
- Generic language fluency
- Hallucination rate in isolation (only as part of unsupported-claim rate)
- Benchmark scores unrelated to IPO document realities
- Claimed regulatory approval (no system claims this)

## Primary Metrics

### 1. Evidence Coverage

**Definition:** Proportion of material sentences with at least one linked evidence object.

**Calculation:**
```
Evidence Coverage = (Sentences with evidence links / Total material sentences) × 100%
```

**Target:** >95%

**Measurement:**
- Extract all sentences from generated offer document
- Classify as "material" (affects investor decision) or "boilerplate"
- For each material sentence, check linked facts and source documents
- Count sentences with valid evidence

**Example Pass:**
```
Sentence: "Revenue from operations in FY2024 was ₹4.21 crore."
Evidence: Audited Financial Statements, page 34, line "Revenue: 42,100,000"
Status: ✓ Covered
```

**Example Fail:**
```
Sentence: "The company has achieved strong brand recognition in the market."
Evidence: None found
Status: ✗ Unsupported (goes to manual review)
```

### 2. Unsupported-Claim Rate

**Definition:** Share of material sentences with no valid supporting evidence.

**Calculation:**
```
Unsupported-Claim Rate = (Sentences without evidence / Total material sentences) × 100%
```

**Target:** <1%

**Measurement:**
- Same as Evidence Coverage, but counting failures
- Unsupported claims should NOT appear in auto-generated text
- They should appear as gap cards marked for manual review

**Acceptable:** Unsupported claims in reviewer-edited sections  
**Not Acceptable:** Unsupported claims in auto-generated sections without flagging

### 3. Numeric Consistency Pass Rate

**Definition:** Proportion of cross-document numeric reconciliations that match or reconcile correctly.

**Calculation:**
```
Consistency Pass = (Matching/reconciled facts / Total fact-pair comparisons) × 100%
```

**Target:** >99%

**Test Cases:**
- Revenue figure: audited statements vs. business section
- Promoter holding: cap table vs. shareholding pattern
- Loan amount: sanction letter vs. debt schedule
- Capital: MOA vs. latest cap table
- Accounting period: all documents aligned on FY end date

**Example:**
```
Test: Revenue FY2024 across 2 documents
Doc 1 (Audited FS): ₹4,21,00,000
Doc 2 (Business Overview): ₹4.21 crore
Result: Match (after normalization) ✓

Test: Promoter holding
Doc 1 (Cap Table): 45.5%
Doc 2 (Shareholding Pattern): 45.3%
Result: Conflict flagged (tolerance 0.5%) ✓
```

### 4. Eligibility-Check Precision

**Definition:** Accuracy of automated eligibility rule checks.

**Calculation:**
```
Precision = (Correct eligibility verdicts / Total eligibility checks) × 100%
```

**Target:** >98%

**Test Approach:**
- Prepare 10-15 test issuers with known eligibility status (passed / failed SEBI screening)
- Feed facts into rule engine
- Compare automated verdict vs. known status
- Document any mismatches and reasons

**Examples:**
- Issuer with ₹1.2 Cr operating profit in 2 of 3 FY → Pass ✓
- Issuer with ₹0.8 Cr operating profit in only 1 of 3 FY → Fail ✓
- Issuer with ₹25 Cr post-issue capital → Pass ✓
- Issuer with ₹26 Cr post-issue capital → Fail ✓

### 5. Gap-Detection Recall

**Definition:** Proportion of deliberately seeded missing-document and bad-data scenarios that the system catches.

**Calculation:**
```
Recall = (Detected gaps / Total seeded gaps) × 100%
```

**Target:** >90%

**Test Approach:**
1. Prepare a complete, clean offer-document corpus
2. Deliberately omit or corrupt facts:
   - Missing: One year of audited financials
   - Missing: Related-party transaction schedule
   - Missing: Promoter background documentation
   - Corrupted: Shareholding total doesn't sum to 100%
   - Corrupted: Operating profit threshold not met
3. Run system and check if gaps are detected
4. Measure false-negative rate

**Examples:**
```
Seeded Gap: Missing FY2023 audited statements
System Detection: ✓ Identified in Stage 4, flagged as critical gap

Seeded Conflict: Cap table shares ≠ shareholding pattern shares
System Detection: ✓ Flagged in reconciliation as high-severity conflict

Seeded Gap: OFS exceeds 20% of issue (SEBI Dec 2024 rule)
System Detection: ✓ Rule check fails with explanation
```

### 6. Reviewer-Edit Distance

**Definition:** Measure of how much banker/CA/lawyer changes the auto-generated draft.

**Metric:**
```
Edit Distance = (Words added + words deleted + words modified) / Total words generated
```

**Target:** Decreasing trend over iterations (shows learning)

**Measurement:**
- Use Word document track-changes or git diff
- Count editorial changes (excluding spelling/formatting)
- Measure reduction across drafts v1 → v2 → v3
- Compare against baseline (fully manual draft time)

**Acceptable Range:**
- Phase 1 (idea): 30-50% edits (still a strong starting point)
- Phase 2 (prototype): 20-30% edits (showing improvement)
- Phase 3 (pilot): 10-20% edits (approaching production quality)

### 7. Time to First Usable Draft

**Definition:** Elapsed time from document upload to reviewer-ready draft.

**Calculation:**
```
TTD = Upload time + Parse time + Extract time + Validate time + Gap resolution time
```

**Target:** Same day for clean cases; escalation for complex cases

**Measurement:**
- Clean case (complete docs, no conflicts): <8 hours
- Standard case (some gaps, minor conflicts): 1-2 days
- Complex case (major gaps or conflicts): 3-5 days

### 8. Abstention Quality

**Definition:** System correctly refuses to invent facts or make unsupported claims.

**Metric:** Manual audit of gap-card quality

**Assessment:**
- Review 20-30 gap cards from live runs
- Judge: Is the gap correctly identified?
- Judge: Is the remediation clear?
- Judge: Did the system skip making something up?

**Target:** 95%+ of gap cards are appropriate and useful

**Example Good Abstention:**
```
Gap Card: "Related-Party Transactions"
Issue: "Related-party transaction schedule missing"
Required For: "SEBI ICDR disclosure requirement"
Evidence Needed: "List of all related-party transactions in last 3 years 
                 with party details, nature, amount, and approval"
Impact: "Cannot draft related-party section without this"
Action: "Request updated schedule from company secretary"
```

**Example Bad Abstention:**
```
Gap Card: "Revenue Growth"
Issue: "Historical revenue data incomplete"
Required For: "Business description and risks"
Evidence Needed: "Detailed revenue trends and explanations"
Impact: "Cannot assess revenue volatility"
Action: "Request management presentation"
← TOO VAGUE; confuses "nice to have" with "required"
```

### 9. Provenance Usability

**Definition:** Can reviewers realistically inspect why a sentence exists?

**Metric:** Timed task with reviewer cohort

**Assessment:**
- Pick 10 sentences from generated document
- Give 5 reviewers each sentence
- Task: "Trace this sentence back to its source. How long does it take?"
- Measure time and accuracy

**Target:** <2 minutes per sentence; accurate source location 95% of time

**Criteria:**
- Inline comments show relevant facts ✓
- Hyperlinks to source documents work ✓
- Evidence matrix is intuitive ✓
- Audit trail shows extraction confidence ✓

### 10. End-to-End User Success

**Definition:** Qualitative assessment from actual merchant bankers using system.

**Metric:** Structured interviews and observation

**Assessment:**
- Run with 3-5 real merchant-banker teams on real (redacted) mandates
- Observation: Do they find the draft useful?
- Interview: Would you use this in production?
- Measurement: Net Promoter Score (NPS), time saved, redraft cycles reduced

**Target:** NPS >50 (promoters) or >40 (bankers); 70%+ say "would use in production"

---

## Secondary Metrics (Planned / Target)

These are tracked but not used as go/no-go gates in Phase 0-1.

| Metric | Definition | Target |
|--------|-----------|--------|
| Citation correctness | Linked facts match sentence claims | >99% |
| Section completeness | All required sections drafted | 100% |
| Regulatory compliance | Generated draft passes exchange pre-check | 100% (target) |
| Turnaround time | Full cycle vs. baseline manual | 50% faster |
| Preparation cost reduction | Banker + promoter time saved | 40% reduction |
| False-negative rate | Material issues missed | <0.5% |
| Reviewer productivity | Edits per hour | Baseline first |
| Issue resolution rate | Gaps closed / total gaps | >85% |

---

## Benchmark Corpus

### Phase 0 Evaluation (Current)

Use **synthetic but realistic** test cases:
- 3-5 constructed company scenarios with complete documentation
- Deliberately seeded gaps and conflicts
- Known correct answers (reconciliations, eligibility status)
- Covers NSE Emerge and BSE SME pathways

### Phase 1 Evaluation (Prototype)

Use **real but redacted** company packs:
- With permission, use 2-3 real SME companies pre-IPO
- Redact sensitive details (company name, exact financials)
- Preserve structure and relationships
- Validate against actual offer documents filed with exchange

### Phase 2+ Evaluation (Pilot)

Use **live IPO mandates** with proper confidentiality agreements:
- Partner with 2-3 merchant bankers
- Run system on active IPOs
- Measure actual time saved and draft quality
- Collect feedback from CA, CS, legal reviewers

---

## Acceptance Criteria for Each Phase

### Phase 0 (Idea Submission)

- ✓ Architecture documented and technically sound
- ✓ Reconciliation engine working on test data
- ✓ Evidence Coverage >80% on synthetic test cases
- ✓ All critical rules implemented and passing
- ✓ API endpoints working as specified
- ✓ Tests passing

### Phase 1 (Prototype)

- ✓ Evidence Coverage >90% on real (redacted) data
- ✓ Unsupported-Claim Rate <2%
- ✓ Numeric Consistency >98%
- ✓ Gap Detection Recall >85%
- ✓ Turnaround time <2 days for clean cases
- ✓ Bankers confirm draft is usable starting point

### Phase 2 (Disclosure Mapping)

- ✓ Evidence Coverage >95%
- ✓ Unsupported-Claim Rate <1%
- ✓ Gap Detection Recall >90%
- ✓ Rule checks passing 100% of test cases
- ✓ Draft covers 80% of offer-document sections
- ✓ Banker feedback: "Would reduce our review time by 30%+"

### Phase 3 (Controlled Drafting)

- ✓ Full offer document generated from facts
- ✓ Evidence Coverage >95%
- ✓ Reviewer edit distance declining
- ✓ User NPS >40
- ✓ Ready for commercial pilot

---

## Metrics NOT Used (Intentionally)

The system is NOT evaluated on:

- **Generic perplexity score:** Irrelevant to regulated documents
- **BLEU/ROUGE against reference drafts:** These metrics reward safe boilerplate, which we want to avoid
- **Hallucination rate from benchmarks:** We measure unsupported claims in context of IPO requirements
- **Speed alone:** Quality matters more; an accurate 1-day draft beats a flawed 2-hour draft
- **Regulator approval:** No system claims to guarantee regulatory approval

---

## Failure Mode Analysis (FMEA)

| Failure | Severity | Likelihood | Detection | Mitigation |
|---------|----------|------------|-----------|-----------|
| LLM invents fact | Critical | Medium | High evidence-coverage audit | Deterministic reconciliation first |
| OCR misses table | High | High | Gap detection + manual validation | Hybrid extraction + QA review |
| Rule evaluation wrong | Critical | Low | Test corpus + external audit | Deterministic logic + test coverage |
| Numeric rounding error | High | Low | Decimal precision testing | Python Decimal throughout |
| Reviewer doesn't trust draft | High | Medium | Usability testing + interviews | Transparent provenance + pilot feedback |

---

## Reporting & Cadence

### During Development
- Weekly: Run reconciliation engine tests
- Bi-weekly: Evaluate on test corpus
- Monthly: Full metrics review and roadmap adjustment

### Pilot Phase
- Daily: Monitor issue resolution
- Weekly: User feedback collection
- Monthly: Comparative analysis vs. baseline

### Production
- Real-time: System monitoring dashboards
- Monthly: Performance and compliance reports
- Quarterly: Third-party audit of sample outputs

---

**Status:** Phase 0 (Idea Submission)  
**Last Updated:** July 2026
