"""Tests for FastAPI endpoints."""

import pytest
from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.models import Observation, ReconciliationRequest


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


class TestHealthEndpoint:
    """Tests for health check endpoint."""

    def test_health_check(self, client):
        """Test health check returns ok status."""
        response = client.get("/health")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert data["service"] == "praroop-reconciliation"


class TestRootEndpoint:
    """Tests for root metadata endpoint."""

    def test_root_metadata(self, client):
        """Test root endpoint returns project metadata."""
        response = client.get("/")

        assert response.status_code == 200
        data = response.json()
        assert data["project_name"] == "Praroop"
        assert data["tagline"] == "From Data Room to Draft"
        assert "version" in data
        assert "status" in data
        assert len(data["team"]) > 0


class TestReconcileEndpoint:
    """Tests for reconciliation endpoint."""

    def test_reconcile_matching_values(self, client):
        """Test reconciliation of matching values."""
        payload = {
            "field": "revenue_from_operations",
            "period": "FY2024-25",
            "observations": [
                {
                    "value": "100000000",
                    "unit": "INR",
                    "source_document": "Audited FS",
                    "page": 1,
                },
                {
                    "value": "100000000",
                    "unit": "INR",
                    "source_document": "Business Overview",
                    "page": 12,
                },
            ],
        }

        response = client.post("/reconcile", json=payload)

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "match"
        assert data["severity"] == "info"
        assert not data["requires_professional_review"]

    def test_reconcile_conflicting_values(self, client):
        """Test reconciliation of conflicting values."""
        payload = {
            "field": "revenue_from_operations",
            "period": "FY2024-25",
            "observations": [
                {
                    "value": "100000000",
                    "unit": "INR",
                    "source_document": "Audited FS",
                    "page": 1,
                },
                {
                    "value": "150000000",
                    "unit": "INR",
                    "source_document": "Business Overview",
                    "page": 12,
                },
            ],
        }

        response = client.post("/reconcile", json=payload)

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "conflict"
        assert data["requires_professional_review"]
        assert "variance_percentage" in data
        assert data["variance_percentage"] > 0

    def test_reconcile_missing_field(self, client):
        """Test validation of missing field."""
        payload = {
            "observations": [
                {
                    "value": "100000000",
                    "unit": "INR",
                    "source_document": "Doc",
                    "page": 1,
                },
            ],
        }

        response = client.post("/reconcile", json=payload)

        assert response.status_code == 422  # Validation error

    def test_reconcile_missing_observations(self, client):
        """Test handling of missing observations."""
        payload = {
            "field": "revenue",
        }

        response = client.post("/reconcile", json=payload)

        assert response.status_code == 422  # Validation error

    def test_reconcile_empty_observations(self, client):
        """Test handling of empty observations list."""
        payload = {
            "field": "revenue",
            "observations": [],
        }

        response = client.post("/reconcile", json=payload)

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "missing"
        assert data["requires_professional_review"]

    def test_reconcile_single_observation(self, client):
        """Test handling of single observation."""
        payload = {
            "field": "revenue",
            "observations": [
                {
                    "value": "100000000",
                    "unit": "INR",
                    "source_document": "Audited FS",
                    "page": 1,
                },
            ],
        }

        response = client.post("/reconcile", json=payload)

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "missing"
        assert data["requires_professional_review"]

    def test_reconcile_within_tolerance(self, client):
        """Test reconciliation within acceptable tolerance."""
        payload = {
            "field": "revenue_from_operations",
            "observations": [
                {
                    "value": "100000000",
                    "unit": "INR",
                    "source_document": "Audited FS",
                    "page": 1,
                },
                {
                    "value": "100500000",
                    "unit": "INR",
                    "source_document": "Business Overview",
                    "page": 12,
                },
            ],
        }

        response = client.post("/reconcile", json=payload)

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "match"
        assert data["severity"] == "low"  # Low severity due to minor variance
        assert not data["requires_professional_review"]

    def test_reconcile_crore_notation(self, client):
        """Test reconciliation with crore notation."""
        payload = {
            "field": "revenue_from_operations",
            "observations": [
                {
                    "value": "4.21",
                    "unit": "Crore",
                    "source_document": "Audited FS",
                    "page": 1,
                },
                {
                    "value": "421000000",
                    "unit": "INR",
                    "source_document": "Business Overview",
                    "page": 12,
                },
            ],
        }

        response = client.post("/reconcile", json=payload)

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "match"

    def test_reconcile_string_values(self, client):
        """Test reconciliation of string values."""
        payload = {
            "field": "company_name",
            "observations": [
                {
                    "value": "Tech Innovations Private Limited",
                    "unit": None,
                    "source_document": "COI",
                    "page": 1,
                },
                {
                    "value": "Tech Innovations Private Limited",
                    "unit": None,
                    "source_document": "Audited FS",
                    "page": 1,
                },
            ],
        }

        response = client.post("/reconcile", json=payload)

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "match"

    def test_reconcile_date_values(self, client):
        """Test reconciliation of date values."""
        payload = {
            "field": "date_of_incorporation",
            "observations": [
                {
                    "value": "2021-06-15",
                    "unit": None,
                    "source_document": "COI",
                    "page": 1,
                },
                {
                    "value": "2021-06-15",
                    "unit": None,
                    "source_document": "MCA Register",
                    "page": 1,
                },
            ],
        }

        response = client.post("/reconcile", json=payload)

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "match"


class TestBatchReconcileEndpoint:
    """Tests for batch reconciliation endpoint."""

    def test_batch_reconcile(self, client):
        """Test batch reconciliation of multiple fields."""
        payload = [
            {
                "field": "revenue",
                "observations": [
                    {
                        "value": "100000000",
                        "unit": "INR",
                        "source_document": "Doc1",
                        "page": 1,
                    },
                    {
                        "value": "100000000",
                        "unit": "INR",
                        "source_document": "Doc2",
                        "page": 1,
                    },
                ],
            },
            {
                "field": "profit",
                "observations": [
                    {
                        "value": "50000000",
                        "unit": "INR",
                        "source_document": "Doc1",
                        "page": 2,
                    },
                    {
                        "value": "55000000",
                        "unit": "INR",
                        "source_document": "Doc2",
                        "page": 2,
                    },
                ],
            },
        ]

        response = client.post("/reconcile-batch", json=payload)

        assert response.status_code == 200
        results = response.json()
        assert len(results) == 2
        assert results[0]["status"] == "match"  # Revenue matches
        assert results[1]["status"] == "conflict"  # Profit conflicts

    def test_batch_reconcile_empty(self, client):
        """Test batch reconciliation with empty list."""
        payload = []

        response = client.post("/reconcile-batch", json=payload)

        assert response.status_code == 200
        results = response.json()
        assert len(results) == 0
