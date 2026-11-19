"""
Network connector for Suricata EVE JSON (E3).
Reads only event_type == 'alert' lines, normalizes to schemas.contracts.NormalizedAlert.
Suricata severity: 1 = high, 2 = medium, 3 = low (per Suricata docs).
"""
import json
import os
from datetime import datetime, timezone
from typing import Any, Dict, Generator, Optional

from schemas.contracts import NormalizedAlert, Severity

SURICATA_SEVERITY = {1: Severity.HIGH, 2: Severity.MEDIUM, 3: Severity.LOW}


def parse_timestamp_utc(raw: str) -> datetime:
    # Suricata: 2026-11-14T07:00:15.123456+0000 ; fromisoformat needs a colon in the offset
    if len(raw) >= 5 and raw[-5] in "+-" and raw[-3] != ":":
        raw = raw[:-2] + ":" + raw[-2:]
    dt = datetime.fromisoformat(raw)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def normalize_eve_alert(event: Dict[str, Any]) -> Optional[NormalizedAlert]:
    if event.get("event_type") != "alert":
        return None
    alert = event.get("alert", {})
    sev = SURICATA_SEVERITY.get(int(alert.get("severity", 3)), Severity.LOW)
    sig_id = alert.get("signature_id")
    return NormalizedAlert(
        alert_id=f"suricata-{event.get('flow_id', '')}-{sig_id}-{event['timestamp']}",
        timestamp_utc=parse_timestamp_utc(event["timestamp"]),
        source="suricata",
        source_raw_id=str(sig_id),
        severity=sev,
        technique_id=None,            # filled by the ATT&CK mapping step, not guessed here
        tactic=None,
        title=alert.get("signature", "Suricata alert"),
        description=alert.get("category", ""),
        host_id=str(event.get("dest_ip", "")),
        indicators=[ip for ip in (event.get("src_ip"), event.get("dest_ip")) if ip],
        raw_data=event,
    )


class SuricataEVEConnector:
    def __init__(self, eve_log_path: str = "/var/log/suricata/eve.json") -> None:
        self.eve_log_path = eve_log_path

    def tail_alerts(self, follow: bool = False) -> Generator[NormalizedAlert, None, None]:
        if not os.path.exists(self.eve_log_path):
            raise FileNotFoundError(f"EVE log not found: {self.eve_log_path}")
        with open(self.eve_log_path, "r", encoding="utf-8") as fh:
            while True:
                line = fh.readline()
                if not line:
                    if not follow:
                        return
                    continue
                try:
                    alert = normalize_eve_alert(json.loads(line))
                except (ValueError, KeyError):
                    continue            # malformed line: skip, do not crash the tail
                if alert:
                    yield alert
