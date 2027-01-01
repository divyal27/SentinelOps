import asyncio
import os
import time
import uuid
from contextlib import asynccontextmanager
from datetime import UTC, datetime

from fastapi import Depends, FastAPI, HTTPException, Query, Request, Response, status
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from src.config import get_settings
from src.database import Base, check_db_connection, engine, get_db
from src.logging_config import configure_logging
from src.metrics import (
    HTTP_REQUEST_DURATION_SECONDS,
    HTTP_REQUESTS_TOTAL,
    INCIDENTS_CREATED_TOTAL,
    INCIDENTS_OPEN_GAUGE,
)
from src.models import Incident
from src.schemas import (
    HealthResponse,
    IncidentCreate,
    IncidentResponse,
    IncidentStatus,
    IncidentUpdate,
    ReadinessResponse,
    Severity,
)

settings = get_settings()
logger = configure_logging(
    level=settings.log_level,
    service=settings.app_name,
    env=settings.app_env,
)
APP_START_TIME = time.monotonic()

# Mutable runtime drill state (only changed when ENABLE_CHAOS_ENDPOINTS=true)
runtime_drill_state = {
    "extra_latency_ms": settings.simulate_latency_ms,
    "fail_readiness": settings.fail_readiness,
}


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    logger.info("SentinelOps API started")
    yield
    logger.info("SentinelOps API shutting down")


app = FastAPI(
    title="SentinelOps Incidents API",
    description="Service incident tracking API built for SRE/DevSecOps observability drills.",
    version=settings.app_version,
    lifespan=lifespan,
)


def _refresh_open_incidents_gauge(db: Session) -> None:
    open_count = db.scalar(
        select(func.count()).select_from(Incident).where(Incident.status != "resolved")
    )
    INCIDENTS_OPEN_GAUGE.set(open_count or 0)


@app.middleware("http")
async def observability_middleware(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    start = time.perf_counter()

    # Optional latency injection for SRE SLO-burn drills
    latency_ms = runtime_drill_state["extra_latency_ms"]
    if latency_ms > 0 and request.url.path.startswith("/api/"):
        await asyncio.sleep(latency_ms / 1000.0)

    response = await call_next(request)
    duration = time.perf_counter() - start
    duration_ms = round(duration * 1000, 2)

    route = request.scope.get("route")
    path_label = route.path if route else request.url.path

    HTTP_REQUESTS_TOTAL.labels(
        method=request.method,
        path=path_label,
        status_code=str(response.status_code),
    ).inc()
    HTTP_REQUEST_DURATION_SECONDS.labels(
        method=request.method,
        path=path_label,
    ).observe(duration)

    response.headers["X-Request-ID"] = request_id
    logger.info(
        "http_request",
        extra={
            "request_id": request_id,
            "method": request.method,
            "path": request.url.path,
            "status_code": response.status_code,
            "duration_ms": duration_ms,
        },
    )
    return response


@app.get("/health", response_model=HealthResponse, tags=["probes"])
def health() -> HealthResponse:
    """Liveness probe: confirms the process is alive."""
    return HealthResponse(
        status="ok",
        service=settings.app_name,
        version=settings.app_version,
        env=settings.app_env,
        uptime_seconds=round(time.monotonic() - APP_START_TIME, 2),
    )


@app.get("/ready", response_model=ReadinessResponse, tags=["probes"])
def ready(db: Session = Depends(get_db)) -> ReadinessResponse:
    """Readiness probe: confirms PostgreSQL/DB connectivity."""
    if runtime_drill_state["fail_readiness"]:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Readiness intentionally failed for SRE drill",
        )
    if not check_db_connection(db):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database connection failed",
        )
    return ReadinessResponse(status="ready", database="connected")


@app.get("/metrics", tags=["observability"])
def metrics() -> Response:
    """Prometheus scrape endpoint."""
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.post(
    "/api/v1/incidents",
    response_model=IncidentResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["incidents"],
)
def create_incident(payload: IncidentCreate, db: Session = Depends(get_db)) -> Incident:
    incident = Incident(
        title=payload.title,
        service=payload.service,
        severity=payload.severity,
        status="open",
        summary=payload.summary,
    )
    db.add(incident)
    db.commit()
    db.refresh(incident)

    INCIDENTS_CREATED_TOTAL.labels(severity=incident.severity, service=incident.service).inc()
    _refresh_open_incidents_gauge(db)
    logger.info("incident_created", extra={"incident_id": incident.id})
    return incident


@app.get("/api/v1/incidents", response_model=list[IncidentResponse], tags=["incidents"])
def list_incidents(
    status_filter: IncidentStatus | None = Query(default=None, alias="status"),
    severity: Severity | None = Query(default=None),
    service: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[Incident]:
    stmt = select(Incident).order_by(Incident.created_at.desc())
    if status_filter:
        stmt = stmt.where(Incident.status == status_filter)
    if severity:
        stmt = stmt.where(Incident.severity == severity)
    if service:
        stmt = stmt.where(Incident.service == service)
    return list(db.scalars(stmt).all())


@app.get("/api/v1/incidents/{incident_id}", response_model=IncidentResponse, tags=["incidents"])
def get_incident(incident_id: int, db: Session = Depends(get_db)) -> Incident:
    incident = db.get(Incident, incident_id)
    if not incident:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Incident not found")
    return incident


@app.patch("/api/v1/incidents/{incident_id}", response_model=IncidentResponse, tags=["incidents"])
def update_incident(
    incident_id: int,
    payload: IncidentUpdate,
    db: Session = Depends(get_db),
) -> Incident:
    incident = db.get(Incident, incident_id)
    if not incident:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Incident not found")

    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(incident, field, value)

    if update_data.get("status") == "resolved" and incident.resolved_at is None:
        incident.resolved_at = datetime.now(UTC)
    elif "status" in update_data and update_data["status"] != "resolved":
        incident.resolved_at = None

    incident.updated_at = datetime.now(UTC)
    db.commit()
    db.refresh(incident)
    _refresh_open_incidents_gauge(db)
    logger.info("incident_updated", extra={"incident_id": incident.id})
    return incident


@app.delete(
    "/api/v1/incidents/{incident_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["incidents"],
)
def delete_incident(incident_id: int, db: Session = Depends(get_db)) -> Response:
    incident = db.get(Incident, incident_id)
    if not incident:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Incident not found")
    db.delete(incident)
    db.commit()
    _refresh_open_incidents_gauge(db)
    logger.info("incident_deleted", extra={"incident_id": incident_id})
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.post("/api/v1/chaos/latency", tags=["chaos"])
def set_chaos_latency(ms: int = Query(..., ge=0, le=10000)):
    """Inject artificial latency (ms) on /api/* routes when chaos drills are enabled."""
    if not settings.enable_chaos_endpoints:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Chaos endpoints disabled",
        )
    runtime_drill_state["extra_latency_ms"] = ms
    logger.warning("chaos_latency_updated", extra={"duration_ms": ms})
    return {"extra_latency_ms": ms}


@app.post("/api/v1/chaos/crash", tags=["chaos"])
def trigger_crash():
    """Force process exit for Kubernetes CrashLoopBackOff drill (when enabled)."""
    if not settings.enable_chaos_endpoints:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Chaos endpoints disabled",
        )
    logger.error("chaos_crash_triggered")
    os._exit(1)
