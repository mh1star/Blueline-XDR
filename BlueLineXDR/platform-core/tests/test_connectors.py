import json
import os
import tempfile
import unittest
import importlib.util, pathlib
_spec = importlib.util.spec_from_file_location(
    "suricata_connector",
    str(pathlib.Path(__file__).resolve().parents[2] / "network-module/suricata-connector/connector.py"))
_mod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_mod)
normalize_eve_alert, parse_timestamp_utc = _mod.normalize_eve_alert, _mod.parse_timestamp_utc
from schemas.contracts import Severity

EVE = {"timestamp": "2026-11-14T07:00:15.123456+0000", "event_type": "alert", "flow_id": 1,
       "src_ip": "10.0.0.50", "dest_ip": "192.168.1.100", "proto": "TCP",
       "alert": {"signature_id": 2010001, "signature": "ET TROJAN C2", "category": "Trojan",
                 "severity": 1}}


class SuricataTests(unittest.TestCase):
    def test_severity_mapping_and_utc(self):
        a = normalize_eve_alert(EVE)
        self.assertEqual(a.severity, Severity.HIGH)
        self.assertEqual(a.timestamp_utc.utcoffset().total_seconds(), 0)
        self.assertIsNone(a.technique_id)          # not guessed

    def test_non_alert_events_ignored(self):
        self.assertIsNone(normalize_eve_alert({"event_type": "dns"}))

    def test_offset_parsing(self):
        self.assertEqual(parse_timestamp_utc("2026-11-14T10:00:00+0300").hour, 7)
