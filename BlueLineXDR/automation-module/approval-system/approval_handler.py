"""
Human-in-the-loop approval (Section 3.22, FR-50, NFR-14).
State machine:  PENDING -> APPROVED | REJECTED | EXPIRED ; APPROVED -> EXECUTED (once).
- Only a PENDING request can be decided; decisions are final.
- An expired request can never be approved.
- can_execute() is True only for APPROVED and not-expired requests; mark_executed() consumes it.
Persistence: in-memory here; the `approvals` table in schema.sql is the durable target.
"""
import uuid
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional

SENSITIVE_ACTIONS = {"ISOLATE_HOST", "TERMINATE_PROCESS", "BLOCK_IP", "DISABLE_ACCOUNT", "DELETE_FILE"}


class ApprovalRequest:
    def __init__(self, action_type: str, target: str, rationale: str, timeout_seconds: int = 1800,
                 now: Optional[datetime] = None):
        if action_type not in SENSITIVE_ACTIONS:
            raise ValueError(f"'{action_type}' is not a sensitive action")
        if not rationale.strip():
            raise ValueError("rationale is required")
        self.approval_id = f"APR-{uuid.uuid4().hex[:10].upper()}"
        self.action_type = action_type
        self.target = target
        self.rationale = rationale
        self.created_at = now or datetime.now(timezone.utc)
        self.expires_at = self.created_at + timedelta(seconds=timeout_seconds)
        self.status = "PENDING"
        self.decided_by: Optional[str] = None
        self.decided_at: Optional[datetime] = None
        self.decision_reason: Optional[str] = None

    def _expire_if_due(self, now: datetime) -> None:
        if self.status == "PENDING" and now > self.expires_at:
            self.status = "EXPIRED"

    def decide(self, analyst_id: str, approve: bool, reason: str,
               now: Optional[datetime] = None) -> None:
        now = now or datetime.now(timezone.utc)
        self._expire_if_due(now)
        if not analyst_id:
            raise ValueError("analyst identity is required")
        if not reason or len(reason.strip()) < 3:
            raise ValueError("a decision reason is required")
        if self.status != "PENDING":
            raise ValueError(f"request already {self.status}; decisions are final")
        self.status = "APPROVED" if approve else "REJECTED"
        self.decided_by = analyst_id
        self.decided_at = now
        self.decision_reason = reason

    def can_execute(self, now: Optional[datetime] = None) -> bool:
        now = now or datetime.now(timezone.utc)
        self._expire_if_due(now)
        return self.status == "APPROVED"

    def mark_executed(self, now: Optional[datetime] = None) -> None:
        if not self.can_execute(now):
            raise PermissionError(f"cannot execute: status is {self.status}")
        self.status = "EXECUTED"

    def to_dict(self) -> Dict[str, object]:
        return {
            "approval_id": self.approval_id, "action_type": self.action_type, "target": self.target,
            "rationale": self.rationale, "status": self.status,
            "created_at": self.created_at.isoformat(), "expires_at": self.expires_at.isoformat(),
            "decided_by": self.decided_by,
            "decided_at": self.decided_at.isoformat() if self.decided_at else None,
            "decision_reason": self.decision_reason,
        }


class ApprovalStore:
    def __init__(self) -> None:
        self._items: Dict[str, ApprovalRequest] = {}

    def create(self, action_type: str, target: str, rationale: str, timeout_seconds: int = 1800) -> ApprovalRequest:
        req = ApprovalRequest(action_type, target, rationale, timeout_seconds)
        self._items[req.approval_id] = req
        return req

    def get(self, approval_id: str) -> ApprovalRequest:
        return self._items[approval_id]  # KeyError if unknown

    def pending(self, now: Optional[datetime] = None) -> List[Dict[str, object]]:
        now = now or datetime.now(timezone.utc)
        out = []
        for r in self._items.values():
            r._expire_if_due(now)
            if r.status == "PENDING":
                out.append(r.to_dict())
        return out

    def decide(self, approval_id: str, analyst_id: str, approve: bool, reason: str) -> ApprovalRequest:
        req = self.get(approval_id)
        req.decide(analyst_id, approve, reason)
        return req
