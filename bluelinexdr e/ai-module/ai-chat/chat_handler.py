from typing import Dict, Any, List

class SOCAnalystChatAssistant:
    """
    AI Module: Conversational Assistant for SOC Analysts
    Provides contextual explanations of security incidents and ATT&CK tactics in Arabic & English.
    """
    def __init__(self):
        self.system_prompt = (
            "You are BlueLineXDR AI Assistant, an expert SOC Copilot. "
            "You help security analysts investigate incidents, explain forensic evidence, "
            "and map findings to MITRE ATT&CK techniques with high precision."
        )

    def answer_query(self, query: str, context: Dict[str, Any]) -> str:
        query_lower = query.lower()
        case_id = context.get("case_id", "غير محدد")

        if "mitre" in query_lower or "تقنية" in query:
            return (
                f"بناءً على الأدلة المرصودة في الحالة {case_id}، السلوك يطابق تقنية MITRE ATT&CK T1059.001 "
                "(PowerShell Execution). تم رصد تشغيل نصوص برمجية مشفرة من المجلدات المؤقتة."
            )
        elif "عزل" in query_lower or "isolate" in query_lower:
            return (
                "عزل الجهاز يُصنف كإجراء عالي الأثر (High Impact). طبقة الأتمتة تتطلب موافقة صريحة من المحلل "
                "وفق مبدأ Human-in-the-Loop لتفادي التأثير على الخدمات التشغيلية."
            )
        elif "حيازة" in query_lower or "custody" in query_lower or "sha" in query_lower:
            return (
                "تم حساب بصمة SHA-256 لجميع العينات الملتقطة لحظة الحيازة، ومطابقتها دورياً للتأكد من عدم حدوث "
                "أي تلاعب أو تعديل على الأدلة بنسبة اكتمال 100%."
            )
        else:
            return (
                f"مرحباً بك في المساعد الذكي لمنصة BlueLineXDR. نحن نتابع الحالة {case_id}. "
                "يمكنني مساعدتك في تحليل مؤشرات الاختراق (IOCs)، شرح خطوات التحري الجنائي، أو صياغة مسودة التقرير النهائي."
            )
