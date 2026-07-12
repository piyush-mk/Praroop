# Regulatory Rule Engine Design

The regulatory rule engine is the deterministic core of Praroop. It encodes disclosure requirements and eligibility rules from SEBI, NSE Emerge, and BSE SME in a version-controlled, machine-checkable format.

## Core Principles

1. **Version-Aware:** Every rule has effective dates so drafts can be validated against any regulatory snapshot
2. **Deterministic:** No subjective judgments; rules are if-then-else logic
3. **Source-Cited:** Every rule includes the regulation, circular, and clause reference
4. **Auditable:** Rule checks leave an audit trail for compliance verification
5. **Maintainable:** Rules are YAML/JSON; non-developers can add new rules

## Rule Structure

### Rule YAML Template

```yaml
rule_id: "SEBI_ICDR_11_1_2024"
version: "1.0"
regulatory_source: "SEBI ICDR Master Circular"
regulation: "Regulation 11(1)"
clause_reference: "Post-Issue Capital"
effective_from: "2024-01-01"
effective_to: null  # null means still active
exchange: "NSE"
exchange_category: "SME"
issuer_category: "SME"

title: "Post-Issue Capital Cap"
description: |
  For SME IPOs on NSE Emerge, the post-issue face-value share capital 
  shall not exceed ₹25 crore.

rule_type: "eligibility"
severity: "critical"
mandatory: true
conditional_on: null  # null means always applies

# The logic that determines if rule passes
logic:
  type: "threshold_check"
  comparison: "lte"  # less than or equal
  fact: "post_issue_face_value_capital"
  threshold: 2500000000  # ₹25 Cr in paise
  unit: "INR"

# What evidence/documents prove compliance
required_evidence:
  - capital_table
  - memorandum_of_association
  - directors_certificate

# What facts must exist to evaluate this rule
required_facts:
  - authorized_capital_current
  - issued_capital_current
  - face_value_per_share
  - number_of_shares_issued

# Whether a professional signoff is required
professional_signoff_required: true
signoff_by: ["company_secretary", "merchant_banker"]

# Validation rules for underlying facts
validation_rules:
  - fact: "number_of_shares_issued"
    must_be: "positive"
  - fact: "face_value_per_share"
    must_be: "positive"
```

## Rule Categories

### 1. Eligibility Rules

These determine if an issuer qualifies for SME listing. Failure = IPO cannot proceed.

**Examples:**

```yaml
# Operating Profit Eligibility (SEBI Dec 2024 tightening)
rule_id: "SEBI_SME_OP_ELIGIBILITY_2024"
title: "Operating Profit Threshold"
description: "Issuer must have operating profit of at least ₹1 crore in 2 of last 3 FY"
rule_type: "eligibility"
severity: "critical"
mandatory: true

logic:
  type: "counting"
  count_fact: "financial_years_with_min_operating_profit"
  threshold: 2
  comparator: "gte"
  min_operating_profit: 100000000  # ₹1 Cr

required_evidence:
  - audited_financial_statements_3_years
  - audit_report

required_facts:
  - operating_profit_fy_minus_2
  - operating_profit_fy_minus_1
  - operating_profit_fy_current
```

```yaml
# Company Age
rule_id: "NSE_EMERGE_TENURE_2024"
title: "Minimum Operating Track Record"
description: "Company must have minimum 3 years of operating track record"
rule_type: "eligibility"
severity: "critical"

logic:
  type: "date_difference"
  start_date_fact: "date_of_incorporation"
  end_date_fact: "current_date"
  minimum_years: 3

required_evidence:
  - certificate_of_incorporation
  - audited_financials
```

### 2. Disclosure Requirement Rules

These specify what must be disclosed and when.

**Examples:**

```yaml
# Objects of Issue Disclosure
rule_id: "SEBI_ICDR_OBJECTS_OF_ISSUE_2024"
title: "Objects of Issue Disclosure"
description: |
  Offer document must disclose specific use of issue proceeds with:
  - Amount allocated to each use
  - Timeline for deployment
  - Expected returns/benefits
rule_type: "disclosure"
severity: "high"
mandatory: true
conditional_on: null

required_facts:
  - objects_of_issue_breakdown
  - deployment_timeline
  - expected_benefits_per_object

validation_rules:
  - fact: "total_proceeds_allocated"
    must_equal: "gross_issue_proceeds"
    tolerance: 0  # Zero tolerance
```

```yaml
# Related Party Disclosure
rule_id: "SEBI_ICDR_RELATED_PARTY_2024"
title: "Related Party Transactions"
description: |
  All related party transactions in last 3 years must be disclosed with:
  - Party details
  - Transaction nature
  - Value
  - Terms vs arm's length
rule_type: "disclosure"
severity: "high"
mandatory: true

required_facts:
  - related_party_transactions_3_years
  - related_party_justification

validation_rules:
  - fact: "related_party_transaction_count"
    if: "greater_than_zero"
    then: "arm_length_analysis_required"
```

### 3. Proceeds Use Constraints

Special category given recent enforcement focus.

```yaml
# OFS Cap (SEBI Dec 2024)
rule_id: "SEBI_SME_OFS_CAP_2024"
title: "Offer for Sale Percentage Cap"
description: |
  OFS (existing shareholder sales) cannot exceed 20% of total issue size
rule_type: "constraint"
severity: "critical"
mandatory: true

logic:
  type: "percentage_check"
  numerator_fact: "offer_for_sale_amount"
  denominator_fact: "total_issue_size"
  max_percentage: 20

required_facts:
  - offer_for_sale_amount
  - fresh_issue_amount
  - total_issue_size

validation_rules:
  - fact: "total_issue_size"
    must_equal: "offer_for_sale_amount + fresh_issue_amount"
    tolerance: 0
```

```yaml
# Proceeds Not for Large Shareholder Repayment (SEBI Dec 2024)
rule_id: "SEBI_SME_PROCEEDS_RESTRICTION_2024"
title: "Proceeds Use Restriction"
description: |
  IPO proceeds cannot be used to repay loans of large shareholders 
  or related parties
rule_type: "constraint"
severity: "critical"
mandatory: true

logic:
  type: "negative_check"
  fact: "proceeds_use_contains_large_shareholder_repayment"
  must_be: false

required_evidence:
  - objects_of_issue_breakdown
  - loan_agreements_of_promoters
  - related_party_transaction_list

required_facts:
  - proceeds_use_categories
  - large_shareholder_loans
  - related_party_loans
```

### 4. Capital Structure Rules

Validate shareholding, cap table consistency.

```yaml
# Shareholding Pattern Consistency
rule_id: "PRAROOP_CAP_TABLE_CONSISTENCY"
title: "Cap Table Sum Validation"
description: |
  Sum of all shareholder holdings (by voting rights) must equal 100%
rule_type: "validation"
severity: "high"

logic:
  type: "aggregate_check"
  aggregate_fact: "total_shareholding_percentage"
  must_equal: 100
  tolerance: 0.01  # Allow 0.01% due to rounding

required_facts:
  - shareholding_pattern_by_director
  - shareholding_pattern_by_promoter
  - shareholding_pattern_by_institution
  - shareholding_pattern_by_public
```

## Rule Versioning Strategy

Each rule has:
- **effective_from:** Date rule became active (default: rule creation date)
- **effective_to:** Date rule stopped applying (null = still active)
- **version:** Semantic version (1.0, 1.1, 2.0)

### Handling Rule Changes

When SEBI issues a new circular:

1. **Backward Compatibility:** Old rules remain with effective_to date
2. **New Rule:** Create with new effective_from date
3. **Grandfathering:** Drafts use rule version as of IPO application date
4. **Re-validation:** On-demand, drafts can be re-run against current rules

**Example: Operating Profit Threshold Change**

```yaml
# Old rule (pre-Dec 2024)
rule_id: "SEBI_SME_OP_ELIGIBILITY_2022"
version: "1.0"
effective_from: "2022-01-01"
effective_to: "2024-12-31"
logic:
  type: "counting"
  count_fact: "financial_years_with_min_operating_profit"
  threshold: 1  # Only 1 FY needed (old rule)

---

# New rule (Dec 2024 onwards)
rule_id: "SEBI_SME_OP_ELIGIBILITY_2024"
version: "2.0"
effective_from: "2024-12-31"
effective_to: null  # Still active
logic:
  type: "counting"
  count_fact: "financial_years_with_min_operating_profit"
  threshold: 2  # Now 2 FYs required (tightened)
```

## Exchange-Specific Rules

### NSE Emerge

- Post-issue capital ≤ ₹25 Cr
- Minimum 3-year track record
- Positive cash accruals for 2 of last 3 years
- Positive net worth
- Operating profit ≥ ₹1 Cr in 2 of last 3 years (as of Dec 2024)

### BSE SME Platform

- Post-issue capital ≤ ₹25 Cr
- Minimum 3-year track record
- Audited financials for last 3 years
- Similar operating profit thresholds

### Mainboard (Future)

- Much higher capital and profit thresholds
- Additional promoter lock-in requirements
- Different disclosure requirements

## Rule Implementation

### Storage

Rules stored as YAML in `rules/` directory:
```
rules/
  sebi/
    ICDR_2024/
      eligibility/
        operating_profit.yaml
        company_age.yaml
      disclosure/
        related_party.yaml
        objects_of_issue.yaml
  nse/
    emerge_2024/
      capital_cap.yaml
  bse/
    sme_2024/
      eligibility.yaml
```

### Evaluation Engine

Python rule engine:

```python
class RuleEvaluator:
    def load_rules(self, effective_date: date) -> List[Rule]:
        """Load all rules active on given date"""
        
    def evaluate(self, issuer_facts: dict, rules: List[Rule]) -> RuleResult:
        """Evaluate all rules against facts"""
        
    def get_rule_failures(self) -> List[RuleFailure]:
        """Get failed rules with explanations"""
        
    def get_required_facts(self, rules: List[Rule]) -> List[str]:
        """What facts are needed to evaluate rules"""
        
    def get_missing_facts(self, issuer_facts: dict) -> List[str]:
        """Which required facts are missing"""
```

### Output Format

```json
{
  "evaluation_date": "2026-07-12",
  "rule_pack_version": "2024-12",
  "total_rules": 47,
  "passed_rules": 45,
  "failed_rules": 2,
  "failures": [
    {
      "rule_id": "SEBI_SME_OP_ELIGIBILITY_2024",
      "title": "Operating Profit Threshold",
      "severity": "critical",
      "status": "failed",
      "reason": "Operating profit ≥ ₹1 Cr found in only 1 of last 3 FY (need 2)",
      "evidence": {
        "fy_2023": {"operating_profit": 50000000, "meets_threshold": false},
        "fy_2024": {"operating_profit": 120000000, "meets_threshold": true},
        "fy_2025": {"operating_profit": 80000000, "meets_threshold": false}
      },
      "recommendation": "Issuer not currently eligible. Eligible from FY2026 if current run-rate maintained."
    }
  ]
}
```

## Gap Analysis Integration

The rule engine feeds into gap analysis:
1. Evaluate all rules with current facts
2. For failed rules, identify missing facts
3. For conditional rules, check if condition is met
4. Generate gap cards:
   - "Need 3 years of audited financials"
   - "Operating profit below threshold; re-check after FY2026 close"
   - "Related party disclosure incomplete"

## Future Extensions

### Post-Listing Rules

Once IPO completes, same rule engine can:
- Monitor compliance with funding use
- Track regulatory filings (quarterly, annual)
- Flag violations in real-time

### Mainboard / Rights / FPO

Extend rule sets for:
- Mainboard eligibility (much higher thresholds)
- Rights issue rules (different disclosure)
- Further Public Offer rules
- Debt issuance rules

### Real-Time Regulatory Sync

Future version could:
- Fetch latest rules from SEBI/NSE/BSE APIs
- Auto-update rule YAML
- Version control in git
- Alert on changes affecting in-progress drafts

---

**Status:** Phase 0 (Idea Submission)  
**Last Updated:** July 2026
