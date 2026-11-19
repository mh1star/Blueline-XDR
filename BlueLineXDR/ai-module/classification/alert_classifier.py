"""
Rule-based alert classifier (E7 baseline). It is a keyword-scoring heuristic, not a trained model.
A trained model must be evaluated on REAL labeled alerts before its accuracy is reported.
"""
from typing import Any, Dict

SUSPICIOUS_TOKENS = ["powershell", "encodedcommand", "cmd.exe", "rundll32", "certutil", "bitsadmin"]
CATEGORIES = ["Malware Execution", "Privilege Escalation", "Benign Anomaly"]


class AlertClassifierAI:
    def predict(self, alert_features: Dict[str, Any]) -> Dict[str, Any]:
        cmd = str(alert_features.get("command_line", "")).lower()
        proc = str(alert_features.get("process_name", "")).lower()
        matches = sum(1 for t in SUSPICIOUS_TOKENS if t in cmd or t in proc)
        if matches >= 2:
            verdict, conf, fp = "Malware Execution", min(0.65 + matches * 0.1, 0.9), False
        elif matches == 1:
            verdict, conf, fp = "Privilege Escalation", 0.6, False
        else:
            verdict, conf, fp = "Benign Anomaly", 0.5, True
        return {
            "predicted_category": verdict,
            "confidence": round(conf, 3),
            "is_likely_false_positive": fp,
            "mitre_technique_suggestion": "T1059.001" if "powershell" in cmd else None,
            "method": "keyword-heuristic",
        }
