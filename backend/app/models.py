"""Pydantic models for Praroop API and data structures."""

from datetime import datetime, date
from decimal import Decimal
from enum import Enum
from typing import Any, Optional, List
from uuid import UUID

from pydantic import BaseModel, Field


class FactCategory(str, Enum):
    """Category of a company fact."""
    FINANCIAL = "financial"
    LEGAL = "legal"
    CORPORATE = "corporate"
    OWNERSHIP = "ownership"
    OPERATIONAL = "operational"
    REGULATORY = "regulatory"


class DataType(str, Enum):
    """Data type of a fact value."""
    STRING = "string"
    INTEGER = "integer"
    DECIMAL = "decimal"
    DATE = "date"
    PERCENTAGE = "percentage"
    CURRENCY = "currency"
    ENTITY = "entity"
    TEXT = "text"
    BOOLEAN = "boolean"


class ExtractionMethod(str, Enum):
    """Method used to extract a fact."""
    NATIVE_TEXT = "native_text"
    OCR = "ocr"
    TABLE = "table"
    MANUAL = "manual"
    LLM = "llm"


class ReviewStatus(str, Enum):
    """Review status of a fact."""
    UNREVIEWED = "unreviewed"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    NEEDS_REVIEW = "needs_review"


class ReconciliationStatus(str, Enum):
    """Status of a reconciliation result."""
    MATCH = "match"
    CONFLICT = "conflict"
    MISSING = "missing"
    NEEDS_REVIEW = "needs_review"


class Severity(str, Enum):
    """Severity level of a finding."""
    INFO = "info"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class BoundingBox(BaseModel):
    """Bounding box for document location."""
    x: float
    y: float
    width: float
    height: float


class Observation(BaseModel):
    """Single observation of a fact value across documents."""
    value: Any
    unit: Optional[str] = None
    source_document: str
    page: Optional[int] = None


class ReconciliationRequest(BaseModel):
    """Request to reconcile a fact across documents."""
    field: str = Field(..., description="Field name being reconciled")
    period: Optional[str] = Field(None, description="Reporting period (e.g., 'FY2024-25')")
    observations: List[Observation] = Field(..., description="All observed values")


class ReconciliationResult(BaseModel):
    """Result of reconciliation between document observations."""
    field_name: str
    status: ReconciliationStatus
    severity: Severity
    period: Optional[str] = None
    observations: List[Observation]
    difference: Optional[str] = None
    variance_percentage: Optional[float] = None
    message: str
    recommended_action: str
    requires_professional_review: bool
    rule_id: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


class HealthCheckResponse(BaseModel):
    """Health check response."""
    status: str
    service: str


class MetadataResponse(BaseModel):
    """Project metadata response."""
    project_name: str
    version: str
    description: str
    tagline: str
    status: str
    team: List[str]


class CompanyFact(BaseModel):
    """A company fact with complete provenance."""
    fact_id: UUID
    issuer_id: UUID
    field_name: str
    category: FactCategory
    value: Any
    data_type: DataType
    unit: Optional[str] = None
    currency: Optional[str] = None
    period_start: Optional[date] = None
    period_end: Optional[date] = None
    as_of_date: Optional[date] = None
    source_document: str
    source_document_id: UUID
    page: Optional[int] = None
    bounding_box: Optional[BoundingBox] = None
    extraction_method: ExtractionMethod
    confidence: float = Field(..., ge=0.0, le=1.0)
    review_status: ReviewStatus
    reviewer: Optional[str] = None
    created_at: datetime
    version: int = 1

    class Config:
        use_enum_values = False
