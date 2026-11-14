from datetime import datetime, timezone
from typing import Optional, Dict, Any

class ApprovalStatus:
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    EXPIRED = "EXPIRED"

class SensitiveActionApproval:
    """
    Implements Section 3.22 (Security of Automation & Human-in-the-Loop)
    High-impact actions (e.g., Isolate Host, Delete File, Terminate Service)
    MUST NEVER be executed autonomously without human consent.
    """
    def __init__(self, action_id: str, action_type: str, target: str, rationale: str, timeout_seconds: int = 1800):
        self.action_id = action_id
        self.action_type = action_type  # 'ISOLATE_HOST', 'TERMINATE_PROCESS', 'BLOCK_IP'
        self.target = target
        self.rationale = rationale
        self.created_at = datetime.now(timezone.utc)
        self.timeout_seconds = timeout_seconds
        self.status = ApprovalStatus.PENDING
        self.decided_by: Optional[str] = None
        self.decided_at: Optional[datetime] = None
        self.decision_reason: Optional[str] = None

    def approve(self, analyst_id: str, reason: str = "Approved by analyst") -> bool:
        if self._is_expired():
            self.status = ApprovalStatus.EXPIRED
            return False
        self.status = ApprovalStatus.APPROVED
        self.decided_by = analyst_id
        self.decided_at = datetime.now(timezone.utc)
        self.decision_reason = reason
        return True

    def reject(self, analyst_id: str, reason: str = "Rejected by analyst") -> bool:
        self.status = ApprovalStatus.REJECTED
        self.decided_by = analyst_id
        self.decided_at = datetime.now(timezone.utc)
        self.decision_reason = reason
        return True

    def can_execute(self) -> bool:
        """Strict gate: Only approved actions can proceed."""
        return self.status == ApprovalStatus.APPROVED and not self._is_expired()

    def _is_expired(self) -> bool:
        elapsed = (datetime.now(timezone.utc) - self.created_at).total_seconds()
        return elapsed > self.timeout_seconds
