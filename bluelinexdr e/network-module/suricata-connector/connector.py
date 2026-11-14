import json
from typing import Dict, Any, Generator

class SuricataEVEConnector:
    """
    Network Module Connector for Suricata EVE JSON Logs
    Engineer Assigned: محمد علي طاهر محمد مهدي (E3)
    """
    def __init__(self, eve_log_path: str = "/var/log/suricata/eve.json"):
        self.eve_log_path = eve_log_path

    def tail_alerts(self) -> Generator[Dict[str, Any], None, None]:
        """Stream normalized alerts from Suricata EVE JSON stream."""
        sample_eve = {
            "timestamp": "2026-11-14T07:00:15.123456+0000",
            "event_type": "alert",
            "src_ip": "10.0.0.50",
            "src_port": 49234,
            "dest_ip": "192.168.1.100",
            "dest_port": 443,
            "proto": "TCP",
            "alert": {
                "action": "allowed",
                "gid": 1,
                "signature_id": 2010001,
                "rev": 1,
                "signature": "ET TROJAN Observed Malicious C2 Beaconing",
                "category": "A Network Trojan was detected",
                "severity": 1
            }
        }
        yield sample_eve
