import time
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.core.config import settings
from app.core.database import get_db
from app.schemas.health import HealthCheckResponse

router = APIRouter()
START_TIME = time.time()


@router.get("", response_model=HealthCheckResponse, summary="Primary System Health Check")
def health_check(db: Session = Depends(get_db)):
    """
    Comprehensive health check verifying:
    - Service responsiveness
    - Database connectivity (executes validation query)
    - Service uptime and environment details
    """
    db_status = "connected"
    db_details = {"driver": db.bind.dialect.name}
    
    try:
        db.execute(text("SELECT 1"))
        db_details["connection"] = "ok"
    except Exception as e:
        db_status = "error"
        db_details["connection"] = "failed"
        db_details["error"] = str(e)

    overall_status = "healthy" if db_status == "connected" else "degraded"

    return HealthCheckResponse(
        status=overall_status,
        timestamp=datetime.now(timezone.utc),
        version=settings.VERSION,
        environment=settings.ENVIRONMENT,
        database={
            "status": db_status,
            **db_details
        },
        services={
            "fastapi": "operational",
            "localization": "en,kn supported",
            "mandi_feed": "ready"
        },
        uptime_seconds=round(time.time() - START_TIME, 2)
    )


@router.get("/ready", status_code=status.HTTP_200_OK, summary="Readiness Probe")
def readiness_check(db: Session = Depends(get_db)):
    """Kubernetes / Docker readiness probe."""
    try:
        db.execute(text("SELECT 1"))
        return {"status": "ready"}
    except Exception as e:
        return {"status": "not_ready", "reason": str(e)}


@router.get("/live", status_code=status.HTTP_200_OK, summary="Liveness Probe")
def liveness_check():
    """Kubernetes / Docker liveness probe."""
    return {"status": "alive"}
