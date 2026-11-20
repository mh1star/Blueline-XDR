"""
BlueLineXDR core API gateway (E5 owns this file; others change it via PR).
- Writes require header `X-API-Token` matching env API_TOKEN (fail-closed if unset).
- Alert/approval/routing state is kept in memory for now; durable tables are in schema.sql
  and must be wired through SQLAlchemy before production use (see docs).
"""
import os
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

import requests
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from schemas.contracts import ArtifactKind, NormalizedAlert, RoutingTarget, Severity
from rule_evaluator import ArtifactInput, RoutingRule, evaluate  # routing-engine
from approval_handler import ApprovalStore                         # approval-system

app = FastAPI(
    title="BlueLineXDR Core API Gateway",
    description="Central orchestration API. All module-to-module traffic goes through here.",
    version="1.0.0",
)

_origins = [o.strip() for o in os.getenv("ALLOWED_ORIGINS", "").split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=_origins,          # explicit list only; no wildcard
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["X-API-Token", "Content-Type"],
)

_alerts: List[Dict[str, Any]] = []
_cases: Dict[str, Dict[str, Any]] = {}
_approvals = ApprovalStore()
_routing_rules: List[RoutingRule] = []


def require_token(x_api_token: Optional[str] = Header(default=None)) -> None:
    expected = os.getenv("API_TOKEN", "")
    if not expected:
        raise HTTPException(status_code=503, detail="API_TOKEN not configured; writes disabled")
    if x_api_token != expected:
        raise HTTPException(status_code=401, detail="invalid token")


class CaseCreate(BaseModel):
    title: str = Field(min_length=3)
    severity: Severity = Severity.LOW


class ArtifactIngest(BaseModel):
    case_id: str
    parent_id: Optional[str] = None
    kind: ArtifactKind
    extension: Optional[str] = None
    source: str
    severity: Severity = Severity.MEDIUM
    sha256: str = Field(min_length=64, max_length=64, pattern=r"^[0-9a-fA-F]{64}$")


class ApprovalDecision(BaseModel):
    approve: bool
    reason: str = Field(min_length=3)


class RouteRequest(BaseModel):
    artifact: ArtifactIngest


@app.get("/health")
def health() -> Dict[str, Any]:
    # Reports only what this process can verify itself.
    return {"status": "healthy", "timestamp": datetime.now(timezone.utc).isoformat()}


@app.post("/api/v1/alerts", status_code=201, dependencies=[Depends(require_token)])
def ingest_alert(alert: NormalizedAlert) -> Dict[str, Any]:
    _alerts.append(alert.model_dump(mode="json"))
    return {"alert_id": alert.alert_id, "status": "accepted"}


@app.get("/api/v1/alerts")
def list_alerts(limit: int = 100) -> List[Dict[str, Any]]:
    return _alerts[-max(1, min(limit, 500)):]


@app.post("/api/v1/cases", status_code=201, dependencies=[Depends(require_token)])
def create_case(case: CaseCreate) -> Dict[str, Any]:
    case_id = f"CASE-{uuid.uuid4().hex[:8].upper()}"
    record = {"case_id": case_id, "title": case.title, "severity": case.severity.value,
              "status": "Open", "created_at": datetime.now(timezone.utc).isoformat()}
    _cases[case_id] = record
    return record


@app.get("/api/v1/cases/{case_id}")
def get_case(case_id: str) -> Dict[str, Any]:
    if case_id not in _cases:
        raise HTTPException(status_code=404, detail="case not found")
    return _cases[case_id]


@app.post("/api/v1/artifacts", status_code=201, dependencies=[Depends(require_token)])
def ingest_artifact(art: ArtifactIngest) -> Dict[str, Any]:
    if art.case_id not in _cases:
        raise HTTPException(status_code=404, detail="case not found")
    decision = evaluate(
        ArtifactInput(artifact_id=str(uuid.uuid4()), kind=art.kind.value, extension=art.extension,
                      source=art.source, severity=art.severity.value.capitalize(), sha256=art.sha256),
        _routing_rules,
    )
    return {"case_id": art.case_id, "kind": art.kind.value, "sha256": art.sha256.lower(),
            "custody_state": "Acquired", "routed_to": decision.target}


@app.get("/api/v1/approvals/pending")
def pending_approvals() -> List[Dict[str, Any]]:
    return _approvals.pending()


@app.post("/api/v1/approvals/{approval_id}/decide", dependencies=[Depends(require_token)])
def decide(approval_id: str, body: ApprovalDecision, x_analyst_id: str = Header(...)) -> Dict[str, Any]:
    try:
        req = _approvals.decide(approval_id, analyst_id=x_analyst_id, approve=body.approve, reason=body.reason)
    except KeyError:
        raise HTTPException(status_code=404, detail="approval not found")
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    return req.to_dict()


@app.post("/api/v1/ai/classify", dependencies=[Depends(require_token)])
def ai_classify(payload: Dict[str, Any]) -> Dict[str, Any]:
    url = os.getenv("AI_ENGINE_URL", "")
    if not url:
        raise HTTPException(status_code=503, detail="AI engine not configured")
    try:
        resp = requests.post(f"{url}/classify", json=payload, timeout=5)
        resp.raise_for_status()
    except requests.RequestException:
        raise HTTPException(status_code=503, detail="AI engine unavailable; rule-based flow continues")
    return resp.json()
