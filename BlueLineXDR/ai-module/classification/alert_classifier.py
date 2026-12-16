"""
Baseline alert classifier (E7 - Week 3/4).
Heuristic/rule-assisted classifier covering the 6 target categories and MITRE ATT&CK hints.
Synthetic dataset evaluation is for structural verification only; real labeled lab data is required for benchmark accuracy.
"""
from typing import Any, Dict, List

CATEGORIES: List[str] = [
    "Malware Execution",
    "Privilege Escalation",
    "Lateral Movement",
    "Data Exfiltration",
    "C2",
    "Benign Anomaly",
]

MALWARE_TOKENS = [
    "encodedcommand", "certutil", "bitsadmin", "mshta", "wscript", "cscript",
    "mimikatz", "dropper", "payload", "shellcode", "invoke-expression", "iex"
]
PRIV_ESC_TOKENS = [
    "runas", "sudo", "uac", "token", "seimpersonate", "sedebugprivilege",
    "privilege", "priv-esc", "persistence", "schtasks", "sc.exe",
    "reg.exe", "reg add", "getsystem", "elevat", "whoami /priv", "bypassuac", "setuid"
]
LATERAL_TOKENS = [
    "psexec", "wmic", "winrm", "rdp", "mstsc", "smb", "admin$", "c$",
    "ipc$", "445", "3389", "5985", "ssh", "lateral"
]
EXFIL_TOKENS = [
    "rclone", "exfil", "mega", "gdrive", "s3://", "ftp", "scp",
    "curl -t", "archive", "7z", "zip", "upload", "exfiltrat"
]
C2_TOKENS = [
    "beacon", "cobalt", "sliver", "meterpreter", "4444", "8443", "1337",
    "c2", "reverse_shell", "reverseshell", "dns tunnel", "heartbeat", "callback"
]
BENIGN_TOKENS = [
    "mpcmdrun", "signatureupdate", "windows update", "wuauclt", "healthcheck",
    "monitoring", "backup_ok", "svchost", "explorer.exe", "taskhostw", "cron"
]


class AlertClassifierAI:
    def _extract_text(self, features: Dict[str, Any]) -> str:
        parts = [
            features.get("command_line", ""),
            features.get("process_name", ""),
            features.get("port", ""),
            features.get("ip", ""),
            features.get("severity", ""),
        ]
        tags = features.get("tags", [])
        if isinstance(tags, list):
            parts.extend(str(t) for t in tags)
        elif tags:
            parts.append(str(tags))
        return " ".join(str(p) for p in parts if p is not None).lower()

    def _count_matches(self, text: str, tokens: List[str]) -> int:
        return sum(1 for tok in tokens if tok in text)

    def predict(self, alert_features: Dict[str, Any]) -> Dict[str, Any]:
        combined = self._extract_text(alert_features)

        scores = {
            "Privilege Escalation": self._count_matches(combined, PRIV_ESC_TOKENS),
            "Lateral Movement": self._count_matches(combined, LATERAL_TOKENS),
            "Data Exfiltration": self._count_matches(combined, EXFIL_TOKENS),
            "C2": self._count_matches(combined, C2_TOKENS),
            "Malware Execution": self._count_matches(combined, MALWARE_TOKENS),
            "Benign Anomaly": self._count_matches(combined, BENIGN_TOKENS),
        }

        if any(tag in combined for tag in ["priv-esc", "persistence"]) and any(
            proc in combined for proc in ["reg.exe", "rundll32.exe"]
        ):
            scores["Privilege Escalation"] += 2

        if any(p in combined for p in ["powershell", "cmd.exe", "rundll32"]) and any(
            k in combined for k in ["-enc", "downloadstring", "frombase64", "temp\\", "appdata", "dropper", "execution"]
        ):
            scores["Malware Execution"] += 1

        # Tie-breaker: prefer Malware Execution when execution/dropper context is present and tied with C2
        if (
            scores["Malware Execution"] > 0
            and scores["Malware Execution"] == scores["C2"]
            and any(t in combined for t in ["dropper", "execution"])
        ):
            best_category = "Malware Execution"
        else:
            best_category = max(scores, key=lambda k: scores[k])

        best_score = scores[best_category]

        if best_score == 0:
            verdict = "Benign Anomaly"
            confidence = 0.5
            is_fp = True
        else:
            verdict = best_category
            confidence = min(0.55 + (best_score * 0.1), 0.92)
            is_fp = verdict == "Benign Anomaly"

        mitre_map = {
            "Malware Execution": "T1059.001" if "powershell" in combined else "T1204",
            "Privilege Escalation": "T1547" if "persistence" in combined else "T1548",
            "Lateral Movement": "T1021",
            "Data Exfiltration": "T1567" if ("rclone" in combined or "443" in combined) else "T1041",
            "C2": "T1071",
            "Benign Anomaly": None,
        }

        return {
            "predicted_category": verdict,
            "confidence": round(confidence, 3),
            "is_likely_false_positive": is_fp,
            "mitre_technique_suggestion": mitre_map.get(verdict),
            "scores": scores,
            "method": "keyword-heuristic",
        }
