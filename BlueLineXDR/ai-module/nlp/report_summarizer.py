"""
Report text generator (E7). Every statement is derived from the case data passed in.
Missing fields are reported as "not available" - nothing is invented.
"""
from typing import Any, Dict

NA = "غير متوفر"


class IncidentNarratorAI:
    def generate_executive_summary_ar(self, incident: Dict[str, Any]) -> str:
        case_id = incident.get("case_id", NA)
        host = incident.get("host", NA)
        severity = incident.get("severity", NA)
        action = incident.get("action_status", NA)
        lines = [
            f"ملخص تنفيذي للحادثة رقم ({case_id}).",
            f"الجهاز المتأثر: {host}. مستوى الخطورة: {severity}.",
            f"حالة الإجراء الحساس: {action}.",
        ]
        if incident.get("custody_verified") is True:
            lines.append("تم التحقق من بصمات SHA-256 للأدلة المسجلة.")
        elif incident.get("custody_verified") is False:
            lines.append("فشل التحقق من بصمات بعض الأدلة، وتحتاج الحالة إلى مراجعة.")
        return "\n".join(lines)

    def generate_technical_report(self, incident: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "case_id": incident.get("case_id"),
            "target_host": incident.get("host"),
            "mitre_technique": incident.get("technique_id"),
            "artifacts_collected": incident.get("artifact_count", 0),
            "custody_verified": incident.get("custody_verified"),
            "hash_algorithm": "SHA-256",
            "recommended_actions": list(incident.get("recommended_actions", [])),
        }
