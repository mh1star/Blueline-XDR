"""
Playbook recommendations (E7). Recommendations only: the AI never executes anything.
Sensitive actions are always marked as requiring human approval.
"""
from typing import Any, Dict, List

SENSITIVE = {"PB-ISOLATE-01", "PB-BLOCK-IP-02", "PB-DISABLE-ACCOUNT-03"}


class ResponseRecommenderAI:
    def recommend(self, incident_type: str, severity: str) -> List[Dict[str, Any]]:
        high = severity.lower() in ("high", "critical")
        recs = []
        if high:
            recs.append({"playbook_id": "PB-ISOLATE-01", "action": "Network isolation",
                         "priority": 1, "requires_human_approval": True})
        recs.append({"playbook_id": "PB-DUMP-MEM-02", "action": "Order-of-volatility memory collection",
                     "priority": len(recs) + 1, "requires_human_approval": False})
        for r in recs:
            assert r["requires_human_approval"] == (r["playbook_id"] in SENSITIVE)
        return recs
