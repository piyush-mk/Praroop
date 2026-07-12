"""Main FastAPI application for Praroop."""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from . import __version__
from .models import (
    HealthCheckResponse,
    MetadataResponse,
    ReconciliationRequest,
    ReconciliationResult,
)
from .reconciliation import ReconciliationEngine

# Initialize FastAPI app
app = FastAPI(
    title="Praroop",
    description="Evidence-first SME IPO preparation workspace",
    version=__version__,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize reconciliation engine
reconciliation_engine = ReconciliationEngine(numeric_tolerance=0.01)


@app.get("/", response_model=MetadataResponse)
async def root() -> MetadataResponse:
    """Get project metadata and description."""
    return MetadataResponse(
        project_name="Praroop",
        version=__version__,
        description="Evidence-first SME IPO preparation workspace that turns scattered company records into structured, validated, source-linked, and reviewer-ready offer-document drafts.",
        tagline="From Data Room to Draft",
        status="idea-submission",
        team=["Piyush Mohapatra (BlackRock Inc.)", "Madhuria Rudra (JPMorgan Chase & Co.)"],
    )


@app.get("/health", response_model=HealthCheckResponse)
async def health_check() -> HealthCheckResponse:
    """Health check endpoint."""
    return HealthCheckResponse(
        status="ok",
        service="praroop-reconciliation",
    )


@app.post("/reconcile", response_model=ReconciliationResult)
async def reconcile(request: ReconciliationRequest) -> ReconciliationResult:
    """
    Reconcile observations of the same fact across documents.

    This endpoint performs deterministic reconciliation of facts extracted
    from multiple source documents. It compares values and returns a structured
    result with:
    - Reconciliation status (match, conflict, missing, needs_review)
    - Severity level (info, low, medium, high, critical)
    - Difference and variance percentage (for numeric conflicts)
    - Human-readable explanation
    - Recommended action
    - Whether professional review is required

    The engine supports:
    - Numeric comparison with configurable tolerance
    - String comparison with normalization
    - Date comparison with day-level tolerance
    - Unit normalization (INR, lakhs, crores)
    - Missing observation detection

    Args:
        request: ReconciliationRequest with field name and observations

    Returns:
        ReconciliationResult with reconciliation status and recommendations

    Raises:
        HTTPException: If request is invalid
    """
    try:
        if not request.field:
            raise HTTPException(
                status_code=400,
                detail="Field name is required",
            )

        if not request.observations:
            raise HTTPException(
                status_code=400,
                detail="At least one observation is required",
            )

        result = reconciliation_engine.reconcile(request)
        return result

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Reconciliation failed: {str(e)}",
        )


@app.post("/reconcile-batch")
async def reconcile_batch(requests: list[ReconciliationRequest]) -> list[ReconciliationResult]:
    """
    Reconcile multiple facts in a single request.

    Args:
        requests: List of reconciliation requests

    Returns:
        List of reconciliation results
    """
    results = []
    for request in requests:
        try:
            result = reconciliation_engine.reconcile(request)
            results.append(result)
        except Exception as e:
            # Include error in result
            results.append(
                ReconciliationResult(
                    field_name=request.field,
                    status="error",
                    severity="critical",
                    observations=request.observations,
                    message=f"Reconciliation error: {str(e)}",
                    recommended_action="Review request and try again.",
                    requires_professional_review=True,
                )
            )

    return results
