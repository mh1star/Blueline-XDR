"""
Single source of truth for data exchanged between modules.
All modules import these; no module defines its own copy.
Import path: add `platform-core/` to PYTHONPATH, then `from schemas.contracts import ...`.
"""
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class Severity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ArtifactKind(str, Enum):
    FILE = "file"
    PROCESS = "process"
    CONNECTION = "connection"
    LOG = "log"
    REGISTRY_KEY = "registry_key"
    EVENT_LOG = "event_log"


class RoutingTarget(str, Enum):
    FORENSICS_HUB = "forensics_hub"
    MALWARE_ANALYSIS = "malware_analysis"
    INTEL_ENRICHMENT = "intel_enrichment"
    MISP = "misp"
    CORTEX = "cortex"
    CYBERCHEF = "cyberchef"
    VELOCIRAPTOR = "velociraptor"
    CASE_MGMT = "case_mgmt"


class NormalizedAlert(BaseModel):
    """Produced by E2 (endpoint) and E3 (network) connectors. Timestamps are UTC ISO-8601."""
    alert_id: str
    timestamp_utc: datetime
    source: str                      # 'wazuh' | 'suricata' | 'velociraptor' | 'osquery'
    source_raw_id: str
    severity: Severity
    technique_id: Optional[str] = None   # MITRE ATT&CK, e.g. 'T1059.001'
    tactic: Optional[str] = None
    title: str
    description: str = ""
    host_id: str
    indicators: List[str] = Field(default_factory=list)
    raw_data: Dict[str, Any] = Field(default_factory=dict)


class Artifact(BaseModel):
    """Produced by E4 (forensics). parent_id is None for the root sample."""
    artifact_id: str
    parent_id: Optional[str] = None
    kind: ArtifactKind
    extension: Optional[str] = None
    source: str                      # 'memory_dump' | 'disk_image' | 'archive' | ...
    severity: Severity
    sha256: str = Field(min_length=64, max_length=64)
    provenance: Dict[str, Any] = Field(default_factory=dict)
    chain_of_custody: List[Dict[str, Any]] = Field(default_factory=list)


class RoutingDecision(BaseModel):
    """Produced by E5 routing engine."""
    decision_id: str
    artifact_id: str
    target: RoutingTarget
    reason: str
    rule_id: Optional[str] = None
    technique_id: Optional[str] = None
    decided_at: datetime
