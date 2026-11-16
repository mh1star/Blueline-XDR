from datetime import datetime, timezone
from typing import List, Dict, Any

class ConsentError(Exception):
    """Raised when forensic examination lacks verified consent."""
    pass

class ConsentValidator:
    """
    Implementation of Algorithm 3.16: Informed Consent Validation Algorithm
    Section 3.16 of BlueLineXDR Architecture.
    Prevents unauthorized or out-of-scope examination of endpoints.
    """
    def __init__(self, audit_logger=None):
        self.audit_logger = audit_logger

    def check_consent(self, host: str, purpose: str, active_consents: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Validates:
        1. Consent state == 'active'
        2. Target host is in scope_hosts
        3. Execution time is within [valid_from, valid_to]
        4. Purpose matches authorized scope
        """
        now = datetime.now(timezone.utc)

        def _dt(v: Any) -> Any:
            if isinstance(v, str):
                v = datetime.fromisoformat(v.replace("Z", "+00:00"))
            if v is not None and v.tzinfo is None:
                v = v.replace(tzinfo=timezone.utc)
            return v

        for consent in active_consents:
            if consent.get("state") != "active":
                continue
            if consent.get("purpose") != purpose:
                continue
            if host not in consent.get("scope_hosts", []):
                continue
            
            valid_from = _dt(consent.get("valid_from"))
            valid_to = _dt(consent.get("valid_to"))
            if valid_from and valid_to:
                if valid_from <= now <= valid_to:
                    if self.audit_logger:
                        self.audit_logger.log(
                            action="consent.verified",
                            target=host,
                            outcome="Success"
                        )
                    return consent

        # Fallback / Denial
        if self.audit_logger:
            self.audit_logger.log(
                action="consent.denied",
                target=host,
                outcome="Denied"
            )
        raise ConsentError(f"Consent validation failed for host {host} with purpose: {purpose}")
