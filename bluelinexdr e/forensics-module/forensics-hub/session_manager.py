from typing import Dict, Any, List
from datetime import datetime, timezone

class ForensicsSessionManager:
    """
    Forensics Hub Session Controller
    Engineer Assigned: زكريا محمد الحيدري (E4)
    Enforces Consent Checking before spinning collection sessions.
    """
    def __init__(self, consent_validator):
        self.consent_validator = consent_validator
        self.active_sessions: Dict[str, Any] = {}

    def start_investigation(self, case_id: int, target_host: str, analyst_id: int, consents: list) -> Dict[str, Any]:
        # Step 1: Enforce informed consent check
        self.consent_validator.check_consent(
            host=target_host,
            purpose="Incident Investigation",
            active_consents=consents
        )

        session_id = f"FS-{case_id}-{int(datetime.now(timezone.utc).timestamp())}"
        session = {
            "session_id": session_id,
            "case_id": case_id,
            "target_host": target_host,
            "analyst_id": analyst_id,
            "started_at": datetime.now(timezone.utc).isoformat(),
            "status": "In_Progress",
            "evidence_items": []
        }
        self.active_sessions[session_id] = session
        return session
