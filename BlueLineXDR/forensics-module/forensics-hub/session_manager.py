"""
Forensics Hub session controller (E4).
Consent is enforced by platform-core/auth/consent_validator.py (Algorithm 3.16).
This module does NOT reimplement consent; it calls the single shared validator.
"""
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List


class ForensicsSessionManager:
    def __init__(self, consent_validator: Any) -> None:
        self.consent_validator = consent_validator
        self.active_sessions: Dict[str, Dict[str, Any]] = {}

    def start_investigation(self, case_id: str, target_host: str, analyst_id: str,
                            consents: List[Dict[str, Any]]) -> Dict[str, Any]:
        # Raises ConsentError if the host is not in scope / window / purpose.
        self.consent_validator.check_consent(host=target_host, purpose="Incident Investigation",
                                             active_consents=consents)
        session_id = f"FS-{uuid.uuid4().hex[:10].upper()}"
        session = {"session_id": session_id, "case_id": case_id, "target_host": target_host,
                   "analyst_id": analyst_id, "started_at": datetime.now(timezone.utc).isoformat(),
                   "status": "In_Progress", "evidence_items": []}
        self.active_sessions[session_id] = session
        return session
