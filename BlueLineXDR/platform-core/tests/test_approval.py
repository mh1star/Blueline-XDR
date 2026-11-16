import unittest
from datetime import datetime, timedelta, timezone
from approval_handler import ApprovalRequest

T0 = datetime(2026, 11, 16, 12, 0, tzinfo=timezone.utc)


class ApprovalTests(unittest.TestCase):
    def new(self, timeout=1800):
        return ApprovalRequest("ISOLATE_HOST", "victim-win10", "C2 beaconing observed", timeout, now=T0)

    def test_pending_cannot_execute(self):
        self.assertFalse(self.new().can_execute(now=T0))

    def test_approved_executes_once(self):
        r = self.new()
        r.decide("analyst1", True, "confirmed by analyst", now=T0)
        self.assertTrue(r.can_execute(now=T0))
        r.mark_executed(now=T0)
        self.assertEqual(r.status, "EXECUTED")
        with self.assertRaises(PermissionError):
            r.mark_executed(now=T0)

    def test_rejected_cannot_later_be_approved(self):
        r = self.new()
        r.decide("analyst1", False, "false positive", now=T0)
        with self.assertRaises(ValueError):
            r.decide("analyst2", True, "changed my mind", now=T0)
        self.assertFalse(r.can_execute(now=T0))

    def test_expired_cannot_be_approved(self):
        r = self.new(timeout=60)
        later = T0 + timedelta(seconds=61)
        with self.assertRaises(ValueError):
            r.decide("analyst1", True, "too late", now=later)
        self.assertEqual(r.status, "EXPIRED")

    def test_reason_and_analyst_required(self):
        r = self.new()
        with self.assertRaises(ValueError):
            r.decide("", True, "reason", now=T0)
        with self.assertRaises(ValueError):
            r.decide("analyst1", True, "", now=T0)

    def test_non_sensitive_action_is_refused(self):
        with self.assertRaises(ValueError):
            ApprovalRequest("READ_LOG", "x", "why")
