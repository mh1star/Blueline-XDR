"""
SOC analyst assistant (E7). Rule-based answers built ONLY from the case context it receives.
It does not claim a technique or an integrity result that is absent from the context.
"""
from typing import Any, Dict

SYSTEM_NOTE = "BlueLineXDR assistant: answers are based on the case data shown; verify before acting."


class SOCAnalystChatAssistant:
    def answer_query(self, query: str, context: Dict[str, Any]) -> str:
        q = query.lower()
        case_id = context.get("case_id", "غير محدد")
        if "mitre" in q or "تقنية" in query:
            tech = context.get("technique_id")
            if tech:
                return f"التقنية المسجلة في الحالة {case_id}: {tech}."
            return f"لا توجد تقنية MITRE مسجلة للحالة {case_id} حتى الآن."
        if "isolate" in q or "عزل" in query:
            return ("عزل الجهاز إجراء عالي الأثر ولا ينفذ إلا بعد موافقة صريحة من المحلل "
                    "(Human-in-the-Loop).")
        if "sha" in q or "custody" in q or "حيازة" in query:
            if context.get("custody_verified") is None:
                return f"لم يتم بعد التحقق من بصمات SHA-256 للحالة {case_id}."
            return ("نتيجة التحقق من بصمات SHA-256: "
                    + ("مطابقة." if context["custody_verified"] else "غير مطابقة، تحتاج مراجعة."))
        return f"أنت تتابع الحالة {case_id}. اسألني عن التقنية أو سلسلة الحيازة أو خطوة العزل."
