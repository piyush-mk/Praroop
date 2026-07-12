"""Tests for reconciliation engine."""

import pytest
from decimal import Decimal

from backend.app.models import (
    Observation,
    ReconciliationRequest,
    ReconciliationStatus,
    Severity,
)
from backend.app.reconciliation import ReconciliationEngine


@pytest.fixture
def engine():
    """Create reconciliation engine instance."""
    return ReconciliationEngine(numeric_tolerance=0.01)


class TestNumericReconciliation:
    """Tests for numeric value reconciliation."""

    def test_exact_match(self, engine):
        """Test exact matching of numeric values."""
        request = ReconciliationRequest(
            field="revenue_from_operations",
            period="FY2024-25",
            observations=[
                Observation(
                    value="100000000",
                    unit="INR",
                    source_document="Audited FS",
                    page=1,
                ),
                Observation(
                    value="100000000",
                    unit="INR",
                    source_document="Business Overview",
                    page=12,
                ),
            ],
        )

        result = engine.reconcile(request)

        assert result.status == ReconciliationStatus.MATCH
        assert result.severity == Severity.INFO
        assert not result.requires_professional_review

    def test_within_tolerance(self, engine):
        """Test values within acceptable tolerance."""
        request = ReconciliationRequest(
            field="revenue_from_operations",
            period="FY2024-25",
            observations=[
                Observation(
                    value="100000000",
                    unit="INR",
                    source_document="Audited FS",
                    page=1,
                ),
                Observation(
                    value="100500000",
                    unit="INR",
                    source_document="Business Overview",
                    page=12,
                ),
            ],
        )

        result = engine.reconcile(request)

        assert result.status == ReconciliationStatus.MATCH
        assert result.severity == Severity.LOW
        assert result.variance_percentage is not None
        assert result.variance_percentage <= 1.0

    def test_significant_conflict(self, engine):
        """Test significant numeric conflict."""
        request = ReconciliationRequest(
            field="revenue_from_operations",
            period="FY2024-25",
            observations=[
                Observation(
                    value="100000000",
                    unit="INR",
                    source_document="Audited FS",
                    page=1,
                ),
                Observation(
                    value="150000000",
                    unit="INR",
                    source_document="Business Overview",
                    page=12,
                ),
            ],
        )

        result = engine.reconcile(request)

        assert result.status == ReconciliationStatus.CONFLICT
        assert result.severity in [Severity.HIGH, Severity.CRITICAL]
        assert result.requires_professional_review
        assert result.variance_percentage is not None
        assert result.variance_percentage > 1.0

    def test_crore_notation(self, engine):
        """Test reconciliation with crore notation."""
        request = ReconciliationRequest(
            field="revenue_from_operations",
            period="FY2024-25",
            observations=[
                Observation(
                    value="4.21",
                    unit="Crore",
                    source_document="Audited FS",
                    page=1,
                ),
                Observation(
                    value="421000000",
                    unit="INR",
                    source_document="Business Overview",
                    page=12,
                ),
            ],
        )

        result = engine.reconcile(request)

        assert result.status == ReconciliationStatus.MATCH

    def test_decimal_precision(self, engine):
        """Test decimal precision handling."""
        request = ReconciliationRequest(
            field="revenue",
            observations=[
                Observation(
                    value=Decimal("100.12345678"),
                    unit="INR",
                    source_document="Doc1",
                    page=1,
                ),
                Observation(
                    value=Decimal("100.12345678"),
                    unit="INR",
                    source_document="Doc2",
                    page=2,
                ),
            ],
        )

        result = engine.reconcile(request)

        assert result.status == ReconciliationStatus.MATCH


class TestStringReconciliation:
    """Tests for string value reconciliation."""

    def test_exact_string_match(self, engine):
        """Test exact string matching."""
        request = ReconciliationRequest(
            field="company_name",
            observations=[
                Observation(
                    value="Tech Innovations Private Limited",
                    unit=None,
                    source_document="Certificate of Incorporation",
                    page=1,
                ),
                Observation(
                    value="Tech Innovations Private Limited",
                    unit=None,
                    source_document="Audited FS",
                    page=1,
                ),
            ],
        )

        result = engine.reconcile(request)

        assert result.status == ReconciliationStatus.MATCH

    def test_normalized_string_match(self, engine):
        """Test string matching with normalization."""
        request = ReconciliationRequest(
            field="company_name",
            observations=[
                Observation(
                    value="TECH INNOVATIONS PRIVATE LIMITED",
                    unit=None,
                    source_document="Doc1",
                    page=1,
                ),
                Observation(
                    value="Tech Innovations Private Limited",
                    unit=None,
                    source_document="Doc2",
                    page=1,
                ),
            ],
        )

        result = engine.reconcile(request)

        assert result.status == ReconciliationStatus.MATCH

    def test_string_conflict(self, engine):
        """Test conflicting string values."""
        request = ReconciliationRequest(
            field="company_name",
            observations=[
                Observation(
                    value="Tech Innovations Pvt Ltd",
                    unit=None,
                    source_document="Doc1",
                    page=1,
                ),
                Observation(
                    value="Tech Solutions Private Limited",
                    unit=None,
                    source_document="Doc2",
                    page=1,
                ),
            ],
        )

        result = engine.reconcile(request)

        assert result.status == ReconciliationStatus.CONFLICT
        assert result.requires_professional_review


class TestDateReconciliation:
    """Tests for date value reconciliation."""

    def test_exact_date_match(self, engine):
        """Test exact date matching."""
        request = ReconciliationRequest(
            field="date_of_incorporation",
            observations=[
                Observation(
                    value="2021-06-15",
                    unit=None,
                    source_document="COI",
                    page=1,
                ),
                Observation(
                    value="2021-06-15",
                    unit=None,
                    source_document="Register",
                    page=1,
                ),
            ],
        )

        result = engine.reconcile(request)

        assert result.status == ReconciliationStatus.MATCH

    def test_date_conflict(self, engine):
        """Test conflicting dates."""
        request = ReconciliationRequest(
            field="date_of_incorporation",
            observations=[
                Observation(
                    value="2021-06-15",
                    unit=None,
                    source_document="COI",
                    page=1,
                ),
                Observation(
                    value="2021-06-20",
                    unit=None,
                    source_document="Register",
                    page=1,
                ),
            ],
        )

        result = engine.reconcile(request)

        assert result.status == ReconciliationStatus.CONFLICT


class TestMissingAndEdgeCases:
    """Tests for missing data and edge cases."""

    def test_missing_observations(self, engine):
        """Test handling of empty observations."""
        request = ReconciliationRequest(
            field="revenue",
            observations=[],
        )

        result = engine.reconcile(request)

        assert result.status == ReconciliationStatus.MISSING
        assert result.requires_professional_review

    def test_single_observation(self, engine):
        """Test handling of single observation."""
        request = ReconciliationRequest(
            field="revenue",
            observations=[
                Observation(
                    value="100000000",
                    unit="INR",
                    source_document="Audited FS",
                    page=1,
                ),
            ],
        )

        result = engine.reconcile(request)

        assert result.status == ReconciliationStatus.MISSING
        assert result.requires_professional_review

    def test_percentage_values(self, engine):
        """Test reconciliation of percentage values."""
        request = ReconciliationRequest(
            field="promoter_shareholding",
            observations=[
                Observation(
                    value="45.5",
                    unit="%",
                    source_document="Cap Table",
                    page=1,
                ),
                Observation(
                    value="45.5",
                    unit="%",
                    source_document="Shareholding Pattern",
                    page=1,
                ),
            ],
        )

        result = engine.reconcile(request)

        assert result.status == ReconciliationStatus.MATCH

    def test_cap_table_sum_validation(self, engine):
        """Test aggregate total validation."""
        # Scenario: Sum of shareholdings should equal 100%
        request = ReconciliationRequest(
            field="total_shareholding_percentage",
            observations=[
                Observation(
                    value="100",
                    unit="%",
                    source_document="Cap Table Summary",
                    page=5,
                ),
            ],
        )

        result = engine.reconcile(request)

        # Single observation, so needs review
        assert result.requires_professional_review


class TestFieldTypeInference:
    """Tests for automatic field type inference."""

    def test_numeric_field_inference(self, engine):
        """Test inference of numeric fields by name."""
        request = ReconciliationRequest(
            field="total_revenue",
            observations=[
                Observation(value="1000000", unit="INR", source_document="Doc1", page=1),
                Observation(value="1000000", unit="INR", source_document="Doc2", page=1),
            ],
        )

        result = engine.reconcile(request)
        # Should be treated as numeric
        assert result.status == ReconciliationStatus.MATCH

    def test_date_field_inference(self, engine):
        """Test inference of date fields by name."""
        request = ReconciliationRequest(
            field="effective_date",
            observations=[
                Observation(value="2026-01-01", unit=None, source_document="Doc1", page=1),
                Observation(value="2026-01-01", unit=None, source_document="Doc2", page=1),
            ],
        )

        result = engine.reconcile(request)
        assert result.status == ReconciliationStatus.MATCH
