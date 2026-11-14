from typing import Dict, Any, List

class AlertClassifierAI:
    """
    AI Module: Alert Classification & False Positive Filtering
    Reduces analyst fatigue by scoring alerts and categorizing tactics.
    """
    def __init__(self):
        self.categories = [
            "Malware Execution",
            "Privilege Escalation",
            "Lateral Movement",
            "Data Exfiltration",
            "Command and Control",
            "Benign Anomaly"
        ]

    def predict(self, alert_features: Dict[str, Any]) -> Dict[str, Any]:
        """
        Classifies incoming alert features, computes confidence and predicts false positive risk.
        """
        command_line = alert_features.get("command_line", "").lower()
        parent_process = alert_features.get("parent_process", "").lower()
        process_name = alert_features.get("process_name", "").lower()

        # Heuristic / Machine Learning rule score
        suspicious_tokens = ["powershell", "encodedcommand", "cmd.exe", "rundll32", "certutil", "bitsadmin"]
        matches = sum(1 for token in suspicious_tokens if token in command_line or token in process_name)

        if matches >= 2:
            verdict = "Malware Execution"
            confidence = min(0.65 + (matches * 0.1), 0.98)
            is_false_positive = False
        elif matches == 1:
            verdict = "Privilege Escalation"
            confidence = 0.75
            is_false_positive = False
        else:
            verdict = "Benign Anomaly"
            confidence = 0.82
            is_false_positive = True

        return {
            "predicted_category": verdict,
            "confidence": round(confidence, 3),
            "is_likely_false_positive": is_false_positive,
            "mitre_technique_suggestion": "T1059.001" if "powershell" in command_line else "T1059"
        }
