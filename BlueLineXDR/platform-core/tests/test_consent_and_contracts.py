import unittest
from datetime import datetime, timedelta, timezone
from consent_validator import ConsentError, ConsentValidator
from schemas.contracts import Artifact, ArtifactKind, Severity
from pydantic import ValidationError

NOW = datetime.now(timezone.utc)
CONSENT = {"state": "active", "purpose": "Incident Investigation", "scope_hosts": ["victim-win10"],
           "valid_from": (NOW - timedelta(hours=1)).isoformat(),
           "valid_to": (NOW + timedelta(hours=1)).isoformat()}


class ConsentTests(unittest.TestCase):
    def test_in_scope_allowed(self):
        ConsentValidator().check_consent("victim-win10", "Incident Investigation", [CONSENT])

    def test_out_of_scope_host_denied(self):
        with self.assertRaises(ConsentError):
            ConsentValidator().check_consent("ceo-laptop", "Incident Investigation", [CONSENT])

    def test_expired_consent_denied(self):
        old = dict(CONSENT, valid_to=(NOW - timedelta(minutes=5)).isoformat())
        with self.assertRaises(ConsentError):
            ConsentValidator().check_consent("victim-win10", "Incident Investigation", [old])


class ContractTests(unittest.TestCase):
    def test_sha256_must_be_64_hex_length(self):
        with self.assertRaises(ValidationError):
            Artifact(artifact_id="a", kind=ArtifactKind.FILE, source="disk_image",
                     severity=Severity.HIGH, sha256="abc")

    def test_valid_artifact(self):
        a = Artifact(artifact_id="a", kind=ArtifactKind.FILE, source="disk_image",
                     severity=Severity.HIGH, sha256="a" * 64)
        self.assertIsNone(a.parent_id)
