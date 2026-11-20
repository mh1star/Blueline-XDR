"""
Algorithm 3.14 - Incident workflow, 13 steps.
- Every step writes a record to `history` (no silent skips).
- Connectors are injected (`connectors` dict). A missing connector produces status
  "not_connected" for that step; it never produces a fake success.
- Step 6 requires the consent check to pass (injected `consent_check`).
- Steps 10-11: a sensitive action creates an approval and the workflow PAUSES
  (status "Awaiting_Human_Approval"). Only resume_after_decision() can run it, and only if
  the approval is APPROVED (checked by ApprovalRequest.can_execute()).
"""
from datetime import datetime, timezone
from typing import Any, Callable, Dict, Optional


class ConsentRequired(Exception):
    pass


class IncidentWorkflowEngine:
    def __init__(self, router: Callable[[Dict[str, Any]], Dict[str, Any]],
                 approvals: Any,
                 consent_check: Optional[Callable[[str], None]] = None,
                 connectors: Optional[Dict[str, Callable[..., Any]]] = None) -> None:
        self.router = router                 # step 5: returns RoutingDecision-like dict
        self.approvals = approvals           # ApprovalStore
        self.consent_check = consent_check   # raises ConsentError if not allowed
        self.connectors = connectors or {}

    def _call(self, name: str, *args: Any) -> Dict[str, Any]:
        fn = self.connectors.get(name)
        if fn is None:
            return {"status": "not_connected", "connector": name}
        return {"status": "ok", "result": fn(*args)}

    def run(self, alert: Dict[str, Any], case_id: str, host_id: str,
            sensitive_action: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
        history = []

        def rec(n: int, name: str, out: Dict[str, Any]) -> Dict[str, Any]:
            history.append({"step": n, "name": name, "output": out,
                            "at": datetime.now(timezone.utc).isoformat()})
            return out

        normalized = rec(1, "validate_normalize", {"status": "ok" if alert.get("alert_id") else "invalid"})
        if normalized["status"] != "ok":
            return {"status": "Failed", "history": history}
        rec(2, "case_link", {"status": "ok", "case_id": case_id})
        enrich = rec(3, "enrich_indicators", self._call("misp_enrich", alert.get("indicators", [])))
        severity = alert.get("severity", "medium")
        rec(4, "classify_severity", {"severity": severity, "enrichment": enrich["status"]})
        route = rec(5, "route_artifact", self.router(alert))

        if self.consent_check is None:
            raise ConsentRequired("no consent checker configured; forensics cannot run")
        self.consent_check(host_id)          # raises if not authorized
        rec(6, "forensics_collection", self._call("volatility_collection", host_id))
        rec(7, "sub_artifact_routing", self._call("sub_artifacts", host_id))
        rec(8, "unified_timeline", self._call("timeline", case_id))
        rec(9, "mitre_mapping", {"technique_id": alert.get("technique_id")})

        pending = None
        if sensitive_action:
            pending = self.approvals.create(sensitive_action["action_type"], sensitive_action["target"],
                                            sensitive_action["rationale"])
            rec(10, "request_human_approval", {"approval_id": pending.approval_id, "status": pending.status})
            rec(11, "execute_sensitive_action", {"status": "Awaiting_Human_Approval"})
            return {"status": "Awaiting_Human_Approval", "approval_id": pending.approval_id,
                    "history": history, "route": route}

        rec(10, "request_human_approval", {"status": "not_required"})
        rec(11, "execute_sensitive_action", {"status": "not_required"})
        return self._finish(history, case_id, rec, route)

    def resume_after_decision(self, approval_id: str, case_id: str, history: list,
                              route: Dict[str, Any]) -> Dict[str, Any]:
        req = self.approvals.get(approval_id)
        if not req.can_execute():
            return {"status": "Stopped", "approval_status": req.status, "history": history}
        fn = self.connectors.get(f"action:{req.action_type}")
        if fn is None:
            out = {"status": "not_connected", "action": req.action_type}
        else:
            out = {"status": "ok", "result": fn(req.target)}
        req.mark_executed()
        history.append({"step": 11, "name": "execute_sensitive_action", "output": out,
                        "at": datetime.now(timezone.utc).isoformat()})
        return self._finish(history, case_id, None, route)

    def _finish(self, history: list, case_id: str, rec: Any, route: Dict[str, Any]) -> Dict[str, Any]:
        def add(n: int, name: str, out: Dict[str, Any]) -> None:
            history.append({"step": n, "name": name, "output": out,
                            "at": datetime.now(timezone.utc).isoformat()})
        add(12, "reports", self._call("reports", case_id))
        add(13, "kpi_dashboards", self._call("kpi", case_id))
        return {"status": "Completed", "history": history, "route": route}
