"""
Threat-intel connector for MISP (E6). Uses the MISP REST API:
POST {url}/attributes/restSearch with the auth key in the Authorization header.
"""
from typing import Any, Dict, List

import requests


class MISPConnector:
    def __init__(self, misp_url: str, auth_key: str, verify_tls: bool = True, timeout: float = 10.0) -> None:
        self.misp_url = misp_url.rstrip("/")
        self.auth_key = auth_key
        self.verify_tls = verify_tls
        self.timeout = timeout

    def search_indicator(self, value: str) -> Dict[str, Any]:
        headers = {"Authorization": self.auth_key, "Accept": "application/json",
                   "Content-Type": "application/json"}
        resp = requests.post(f"{self.misp_url}/attributes/restSearch", headers=headers,
                             json={"value": value, "returnFormat": "json", "limit": 20},
                             verify=self.verify_tls, timeout=self.timeout)
        resp.raise_for_status()
        attrs: List[Dict[str, Any]] = resp.json().get("response", {}).get("Attribute", [])
        return {"query": value, "found": bool(attrs), "matches": len(attrs),
                "event_ids": sorted({a.get("event_id") for a in attrs if a.get("event_id")}),
                "tags": sorted({t.get("name") for a in attrs for t in a.get("Tag", []) if t.get("name")})}
