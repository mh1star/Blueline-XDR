import unittest
from approval_handler import ApprovalStore
from workflow_engine import ConsentRequired, IncidentWorkflowEngine

ALERT = {"alert_id": "A1", "severity": "high", "indicators": ["10.0.0.5"], "technique_id": "T1059.001"}
ACTION = {"action_type": "ISOLATE_HOST", "target": "victim-win10", "rationale": "C2 beaconing"}


def router(_alert):
    return {"target": "forensics_hub"}


def allowed(host):
    return None


def denied(host):
    raise PermissionError("no consent")


class WorkflowTests(unittest.TestCase):
    def engine(self, consent=allowed):
        store = ApprovalStore()
        return IncidentWorkflowEngine(router, store, consent_check=consent), store

    def test_sensitive_action_pauses_and_never_runs_without_approval(self):
        calls = []
        eng, store = self.engine()
        eng.connectors["action:ISOLATE_HOST"] = lambda t: calls.append(t)
        out = eng.run(ALERT, "CASE-1", "victim-win10", sensitive_action=ACTION)
        self.assertEqual(out["status"], "Awaiting_Human_Approval")
        self.assertEqual(calls, [])

    def test_approved_action_runs_after_decision(self):
        calls = []
        eng, store = self.engine()
        eng.connectors["action:ISOLATE_HOST"] = lambda t: calls.append(t) or "isolated"
        out = eng.run(ALERT, "CASE-1", "victim-win10", sensitive_action=ACTION)
        store.decide(out["approval_id"], "analyst1", True, "confirmed")
        final = eng.resume_after_decision(out["approval_id"], "CASE-1", out["history"], out["route"])
        self.assertEqual(final["status"], "Completed")
        self.assertEqual(calls, ["victim-win10"])

    def test_rejected_action_is_stopped(self):
        calls = []
        eng, store = self.engine()
        eng.connectors["action:ISOLATE_HOST"] = lambda t: calls.append(t)
        out = eng.run(ALERT, "CASE-1", "victim-win10", sensitive_action=ACTION)
        store.decide(out["approval_id"], "analyst1", False, "false positive")
        final = eng.resume_after_decision(out["approval_id"], "CASE-1", out["history"], out["route"])
        self.assertEqual(final["status"], "Stopped")
        self.assertEqual(calls, [])

    def test_forensics_blocked_without_consent(self):
        eng, _ = self.engine(consent=denied)
        with self.assertRaises(PermissionError):
            eng.run(ALERT, "CASE-1", "victim-win10")

    def test_no_consent_checker_means_no_forensics(self):
        eng = IncidentWorkflowEngine(router, ApprovalStore(), consent_check=None)
        with self.assertRaises(ConsentRequired):
            eng.run(ALERT, "CASE-1", "victim-win10")

    def test_missing_connector_is_reported_not_faked(self):
        eng, _ = self.engine()
        out = eng.run(ALERT, "CASE-1", "victim-win10")
        self.assertEqual(out["status"], "Completed")
        misp = [h for h in out["history"] if h["step"] == 3][0]["output"]
        self.assertEqual(misp["status"], "not_connected")
        self.assertEqual([h["step"] for h in out["history"]], list(range(1, 14)))
