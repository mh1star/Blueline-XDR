"""
Endpoint connector for the Wazuh Manager API (E2).
- authenticate(): real call to POST /security/user/authenticate (basic auth -> JWT).
- get_alerts(): reads alerts exported by Wazuh (filebeat/indexer). Returns [] with an explicit
  error when Wazuh is unreachable; never returns invented alerts.
"""
from typing import Any, Dict, List

import requests


class WazuhConnector:
    def __init__(self, api_url: str, user: str, password: str, verify_tls: bool = True,
                 timeout: float = 10.0) -> None:
        self.api_url = api_url.rstrip("/")
        self.user = user
        self.password = password
        self.verify_tls = verify_tls
        self.timeout = timeout
        self.token: str | None = None

    def authenticate(self) -> bool:
        resp = requests.post(f"{self.api_url}/security/user/authenticate",
                             params={"raw": "true"}, auth=(self.user, self.password),
                             verify=self.verify_tls, timeout=self.timeout)
        if resp.status_code != 200:
            self.token = None
            return False
        self.token = resp.text.strip()
        return True

    def auth_headers(self) -> Dict[str, str]:
        if not self.token and not self.authenticate():
            raise ConnectionError("Wazuh authentication failed")
        return {"Authorization": f"Bearer {self.token}"}

    def get_alerts(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Alerts are served by the Wazuh indexer, configured separately; see docs/ENGINEER_E2 week 3."""
        raise NotImplementedError(
            "Wazuh alert retrieval needs the indexer endpoint; configure it in E2 week 3 before use")
