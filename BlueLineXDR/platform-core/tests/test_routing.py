import unittest
from rule_evaluator import ArtifactInput, RoutingRule, evaluate


def art(**kw):
    base = dict(artifact_id="1", kind="file", extension=".exe", source="disk_image",
                severity="High", sha256="0" * 64)
    base.update(kw)
    return ArtifactInput(**base)


class RoutingTests(unittest.TestCase):
    def test_more_specific_rule_wins_at_equal_priority(self):
        rules = [RoutingRule(rule_id="R1", priority=10, match_kind="file", target_tool="cortex"),
                 RoutingRule(rule_id="R2", priority=10, match_kind="file", match_extension=".exe",
                             target_tool="misp")]
        self.assertEqual(evaluate(art(), rules).target, "misp")

    def test_no_match_falls_back_to_case_mgmt(self):
        d = evaluate(art(kind="process", extension=None, source="memory_dump"), [])
        self.assertEqual(d.target, "case_mgmt")

    def test_unknown_target_is_rejected(self):
        with self.assertRaises(ValueError):
            RoutingRule(rule_id="X", priority=1, target_tool="made_up_tool")

    def test_disabled_rule_is_ignored(self):
        rules = [RoutingRule(rule_id="R1", priority=1, enabled=False, target_tool="misp")]
        self.assertEqual(evaluate(art(), rules).target, "case_mgmt")
