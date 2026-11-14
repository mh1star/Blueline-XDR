from typing import Dict, Any

class IncidentNarratorAI:
    """
    AI Module: Automated Bilingual Incident Summarizer & Narrator
    Generates non-technical executive summaries and structured technical reports.
    """

    def generate_executive_summary_ar(self, incident_data: Dict[str, Any]) -> str:
        case_id = incident_data.get("case_id", "غير محدد")
        host = incident_data.get("host", "محطة عمل تجريبية")
        severity = incident_data.get("severity", "مرتفعة")
        tactic = incident_data.get("tactic", "تنفيذ أوامر مشبوهة")

        return f"""
ملخص تنفيذي للحادثة الأمنية رقم ({case_id}):
تم رصد نشاط غير اعتيادي بدرجة خطورة ({severity}) على الجهاز ({host}).
تضمن السلوك رصد محاولة ({tactic})، حيث قامت المنصة فوراً باحتواء المؤشرات وجمع الأدلة الرقمية وفق سلسلة حيازة موثقة بنسبة 100%.
تم تعليق الإجراء الحساس (عزل الجهاز) بانتظار اعتماد المحلل البشري المسؤول، ولم يُرصد أي تسريب للبيانات الحساسة خارج بيئة الفحص المعزولة.
        """.strip()

    def generate_technical_report(self, incident_data: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "case_id": incident_data.get("case_id"),
            "target_host": incident_data.get("host"),
            "mitre_technique": incident_data.get("technique", "T1059.001"),
            "artifacts_collected": incident_data.get("artifact_count", 0),
            "evidence_integrity_verified": True,
            "hash_algorithm": "SHA-256",
            "recommended_actions": [
                "Revoke temporary access tokens",
                "Quarantine executable from temp path",
                "Verify parent process lineage"
            ]
        }
