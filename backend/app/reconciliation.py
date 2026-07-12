"""Deterministic reconciliation engine for fact comparison."""

from datetime import datetime
from decimal import Decimal, InvalidOperation
from typing import Any, List, Optional, Tuple

from .models import (
    Observation,
    ReconciliationRequest,
    ReconciliationResult,
    ReconciliationStatus,
    Severity,
)


class ReconciliationEngine:
    """Core deterministic reconciliation engine for comparing facts."""

    def __init__(self, numeric_tolerance: float = 0.01):
        """
        Initialize reconciliation engine.

        Args:
            numeric_tolerance: Tolerance for numeric comparisons as decimal (0.01 = 1%)
        """
        self.numeric_tolerance = numeric_tolerance

    def reconcile(self, request: ReconciliationRequest) -> ReconciliationResult:
        """
        Reconcile observations of the same field across documents.

        Args:
            request: Reconciliation request with field and observations

        Returns:
            ReconciliationResult with status, severity, and recommendation
        """
        if not request.observations:
            return self._missing_result(request)

        if len(request.observations) == 1:
            return self._single_observation_result(request)

        # Try to determine field type and reconcile
        field_type = self._infer_field_type(request)

        if field_type == "numeric":
            return self._reconcile_numeric(request)
        elif field_type == "date":
            return self._reconcile_date(request)
        elif field_type == "string":
            return self._reconcile_string(request)
        else:
            return self._reconcile_generic(request)

    def _infer_field_type(self, request: ReconciliationRequest) -> str:
        """Infer the type of field being reconciled."""
        # Check field name for hints
        numeric_keywords = [
            "revenue", "profit", "amount", "capital", "shareholding",
            "percentage", "rate", "cost", "price", "value", "total",
            "income", "expense", "assets", "liabilities"
        ]
        date_keywords = [
            "date", "period", "year", "from", "to", "effective", "expiry"
        ]

        field_lower = request.field.lower()

        for keyword in numeric_keywords:
            if keyword in field_lower:
                return "numeric"

        for keyword in date_keywords:
            if keyword in field_lower:
                return "date"

        # Try to parse first observation value
        if request.observations:
            try:
                self._to_decimal(request.observations[0].value)
                return "numeric"
            except (ValueError, InvalidOperation, TypeError):
                pass

        return "string"

    def _reconcile_numeric(self, request: ReconciliationRequest) -> ReconciliationResult:
        """Reconcile numeric values with tolerance."""
        try:
            # Normalize all values to Decimal
            normalized = []
            for obs in request.observations:
                try:
                    value = self._to_decimal(obs.value)
                    normalized.append((value, obs))
                except (ValueError, InvalidOperation, TypeError):
                    # Cannot parse as number
                    return self._reconcile_as_string(request)

            # All values are numeric - compare them
            if len(set(v for v, _ in normalized)) == 1:
                # All match
                return ReconciliationResult(
                    field_name=request.field,
                    status=ReconciliationStatus.MATCH,
                    severity=Severity.INFO,
                    period=request.period,
                    observations=request.observations,
                    message=f"All observations of {request.field} match.",
                    recommended_action="No action required.",
                    requires_professional_review=False,
                )

            # Check if within tolerance
            min_val = min(v for v, _ in normalized)
            max_val = max(v for v, _ in normalized)

            if min_val == 0:
                variance_pct = 100.0  # Division by zero case
            else:
                variance_pct = float((max_val - min_val) / abs(min_val) * 100)

            if variance_pct <= self.numeric_tolerance * 100:
                # Within tolerance
                return ReconciliationResult(
                    field_name=request.field,
                    status=ReconciliationStatus.MATCH,
                    severity=Severity.LOW,
                    period=request.period,
                    observations=request.observations,
                    difference=str(max_val - min_val),
                    variance_percentage=variance_pct,
                    message=f"Values of {request.field} are within acceptable tolerance ({variance_pct:.2f}%).",
                    recommended_action="Accept minor variance or reconcile with source documents.",
                    requires_professional_review=False,
                )

            # Conflict - significant variance
            return ReconciliationResult(
                field_name=request.field,
                status=ReconciliationStatus.CONFLICT,
                severity=self._severity_for_variance(variance_pct),
                period=request.period,
                observations=request.observations,
                difference=str(max_val - min_val),
                variance_percentage=variance_pct,
                message=(
                    f"Significant variance detected for {request.field}. "
                    f"Range: {min_val} to {max_val} (variance: {variance_pct:.2f}%)"
                ),
                recommended_action="Professional review required to identify authoritative source.",
                requires_professional_review=True,
            )

        except Exception:
            return self._reconcile_as_string(request)

    def _reconcile_string(self, request: ReconciliationRequest) -> ReconciliationResult:
        """Reconcile string values with normalization."""
        normalized_values = [
            (self._normalize_string(str(obs.value)), obs) for obs in request.observations
        ]

        unique_values = set(v for v, _ in normalized_values)

        if len(unique_values) == 1:
            return ReconciliationResult(
                field_name=request.field,
                status=ReconciliationStatus.MATCH,
                severity=Severity.INFO,
                period=request.period,
                observations=request.observations,
                message=f"All observations of {request.field} match after normalization.",
                recommended_action="No action required.",
                requires_professional_review=False,
            )

        # Conflict in string values
        return ReconciliationResult(
            field_name=request.field,
            status=ReconciliationStatus.CONFLICT,
            severity=Severity.MEDIUM,
            period=request.period,
            observations=request.observations,
            message=(
                f"Different values found for {request.field}: "
                f"{', '.join(sorted(unique_values))}"
            ),
            recommended_action="Professional review required to determine correct value.",
            requires_professional_review=True,
        )

    def _reconcile_date(self, request: ReconciliationRequest) -> ReconciliationResult:
        """Reconcile date values."""
        from dateutil import parser as date_parser

        try:
            parsed_dates = []
            for obs in request.observations:
                try:
                    dt = date_parser.parse(str(obs.value)).date()
                    parsed_dates.append((dt, obs))
                except (ValueError, TypeError):
                    return self._reconcile_as_string(request)

            if len(set(d for d, _ in parsed_dates)) == 1:
                return ReconciliationResult(
                    field_name=request.field,
                    status=ReconciliationStatus.MATCH,
                    severity=Severity.INFO,
                    period=request.period,
                    observations=request.observations,
                    message=f"All dates for {request.field} match.",
                    recommended_action="No action required.",
                    requires_professional_review=False,
                )

            # Check if dates are close (within 1 day)
            dates = [d for d, _ in parsed_dates]
            min_date = min(dates)
            max_date = max(dates)
            days_diff = (max_date - min_date).days

            if days_diff <= 1:
                severity = Severity.LOW
                action = "Accept minor date variance (within 1 day)."
            else:
                severity = Severity.HIGH
                action = "Professional review required for date discrepancy."

            return ReconciliationResult(
                field_name=request.field,
                status=ReconciliationStatus.CONFLICT,
                severity=severity,
                period=request.period,
                observations=request.observations,
                difference=f"{days_diff} days",
                message=f"Dates for {request.field} differ by {days_diff} days ({min_date} vs {max_date}).",
                recommended_action=action,
                requires_professional_review=severity in [Severity.HIGH, Severity.CRITICAL],
            )

        except Exception:
            return self._reconcile_as_string(request)

    def _reconcile_generic(self, request: ReconciliationRequest) -> ReconciliationResult:
        """Generic reconciliation for unknown types."""
        return self._reconcile_as_string(request)

    def _reconcile_as_string(self, request: ReconciliationRequest) -> ReconciliationResult:
        """Fallback: treat all values as strings."""
        return self._reconcile_string(request)

    def _single_observation_result(self, request: ReconciliationRequest) -> ReconciliationResult:
        """Handle case with only one observation."""
        return ReconciliationResult(
            field_name=request.field,
            status=ReconciliationStatus.MISSING,
            severity=Severity.MEDIUM,
            period=request.period,
            observations=request.observations,
            message=(
                f"Only one source found for {request.field}. "
                "Cannot reconcile across documents."
            ),
            recommended_action="Verify value from additional sources or mark as confirmed.",
            requires_professional_review=True,
        )

    def _missing_result(self, request: ReconciliationRequest) -> ReconciliationResult:
        """Handle case with no observations."""
        return ReconciliationResult(
            field_name=request.field,
            status=ReconciliationStatus.MISSING,
            severity=Severity.HIGH,
            period=request.period,
            observations=[],
            message=f"No observations found for {request.field}.",
            recommended_action="Locate and provide supporting documentation.",
            requires_professional_review=True,
        )

    @staticmethod
    def _to_decimal(value: Any) -> Decimal:
        """Convert value to Decimal for precise numeric handling."""
        if isinstance(value, Decimal):
            return value

        if isinstance(value, (int, float)):
            return Decimal(str(value))

        if isinstance(value, str):
            # Remove common formatting
            value_clean = value.replace(",", "").replace("₹", "").strip()
            # Handle crore notation
            if value_clean.lower().endswith("cr") or value_clean.lower().endswith("crore"):
                numeric_part = value_clean[:-2].strip()
                return Decimal(numeric_part) * Decimal(10000000)
            # Handle lakh notation
            if value_clean.lower().endswith("lh") or value_clean.lower().endswith("lakh"):
                numeric_part = value_clean[:-2].strip()
                return Decimal(numeric_part) * Decimal(100000)

            return Decimal(value_clean)

        raise ValueError(f"Cannot convert {value} to Decimal")

    @staticmethod
    def _normalize_string(value: str) -> str:
        """Normalize string for comparison."""
        return value.strip().lower()

    @staticmethod
    def _severity_for_variance(variance_pct: float) -> Severity:
        """Determine severity based on variance percentage."""
        if variance_pct <= 1:
            return Severity.LOW
        elif variance_pct <= 5:
            return Severity.MEDIUM
        elif variance_pct <= 10:
            return Severity.HIGH
        else:
            return Severity.CRITICAL
