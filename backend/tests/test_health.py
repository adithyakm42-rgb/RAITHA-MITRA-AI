from datetime import datetime
from app.api.v1.endpoints.health import health_check, readiness_check, liveness_check
from app.main import root


def test_root_endpoint():
    result = root()
    assert "RAITHA MITRA" in result["app"]
    assert result["version"] == "1.0.0"
    assert result["health"] == "/health"
    assert result["docs"] == "/docs"


def test_health_check_endpoint(db_session):
    result = health_check(db=db_session)
    assert result.status == "healthy"
    assert result.version == "1.0.0"
    assert result.environment == "development"
    assert result.database["status"] == "connected"
    assert result.database["connection"] == "ok"
    assert result.services["fastapi"] == "operational"
    assert result.services["localization"] == "en,kn supported"
    assert result.uptime_seconds is not None
    assert isinstance(result.timestamp, datetime)


def test_readiness_probe(db_session):
    result = readiness_check(db=db_session)
    assert result == {"status": "ready"}


def test_liveness_probe():
    result = liveness_check()
    assert result == {"status": "alive"}
