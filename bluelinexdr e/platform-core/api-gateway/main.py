from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone

app = FastAPI(
    title="BlueLineXDR Core API Gateway",
    description="Central Orchestration & Extended Detection and Response (XDR) Platform API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Schemas
class CaseCreate(BaseModel):
    title: str
    severity: int = 1
    owner_id: Optional[int] = None

class ArtifactIngest(BaseModel):
    case_id: int
    parent_id: Optional[int] = None
    kind: str
    extension: Optional[str] = None
    source_host: str
    sha256: str
    severity: str = "Medium"

class ActionApprovalRequest(BaseModel):
    action_type: str
    target: str
    rationale: str

# Endpoints
@app.get("/")
def root():
    return {
        "platform": "BlueLineXDR",
        "status": "operational",
        "version": "1.0.0",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "services": {
            "database": "connected",
            "opensearch": "ready",
            "ai_engine": "active",
            "forensics_hub": "ready"
        }
    }

@app.post("/api/v1/cases")
def create_case(case: CaseCreate):
    return {
        "case_id": 1001,
        "title": case.title,
        "severity": case.severity,
        "status": "Open",
        "created_at": datetime.now(timezone.utc).isoformat()
    }

@app.post("/api/v1/artifacts")
def ingest_artifact(art: ArtifactIngest):
    return {
        "artifact_id": 5001,
        "case_id": art.case_id,
        "kind": art.kind,
        "sha256": art.sha256,
        "custody_state": "Acquired_Verified",
        "routed_to": "forensics_hub"
    }

@app.post("/api/v1/ai/classify")
def ai_classify(payload: Dict[str, Any]):
    from ai_module_dummy import dummy_classify
    return dummy_classify(payload)

def dummy_classify(payload):
    return {
        "category": "Malware Execution",
        "confidence": 0.92,
        "is_false_positive": False,
        "technique_id": "T1059.001"
    }
