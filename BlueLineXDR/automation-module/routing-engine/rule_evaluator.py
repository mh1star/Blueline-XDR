"""
Algorithm 3.12 - Routing evaluation.
1. Filter: ignore disabled rules and rules whose set criteria do not match.
2. Specificity: number of set criteria among (extension, source, severity) that matched.
3. Sort: priority ascending (lower = first), then specificity descending.
4. Fallback: no match -> case_mgmt.
Targets must be members of schemas.contracts.RoutingTarget.
"""
from typing import List, Optional

from pydantic import BaseModel, field_validator

from schemas.contracts import RoutingTarget


class ArtifactInput(BaseModel):
    artifact_id: str
    kind: str                      # file | process | connection | log | registry_key | event_log
    extension: Optional[str] = None
    source: str
    severity: str                  # Low | Medium | High | Critical (compared case-insensitively)
    sha256: str


class RoutingRule(BaseModel):
    rule_id: str
    priority: int
    enabled: bool = True
    match_kind: Optional[str] = None
    match_extension: Optional[str] = None
    match_source: Optional[str] = None
    match_severity: Optional[str] = None
    target_tool: str
    technique_id: Optional[str] = None
    description: Optional[str] = None

    @field_validator("target_tool")
    @classmethod
    def _known_target(cls, v: str) -> str:
        valid = {t.value for t in RoutingTarget}
        if v not in valid:
            raise ValueError(f"unknown routing target '{v}'; expected one of {sorted(valid)}")
        return v


class RoutingDecision(BaseModel):
    target: str
    reason: str
    rule_id: Optional[str] = None
    technique_id: Optional[str] = None


def _eq(a: Optional[str], b: Optional[str]) -> bool:
    return a is None or (b is not None and a.lower() == b.lower())


def evaluate(artifact: ArtifactInput, rules: List[RoutingRule]) -> RoutingDecision:
    matched = []
    for rule in rules:
        if not rule.enabled:
            continue
        if not (_eq(rule.match_kind, artifact.kind)
                and _eq(rule.match_extension, artifact.extension)
                and _eq(rule.match_source, artifact.source)
                and _eq(rule.match_severity, artifact.severity)):
            continue
        specificity = sum(bool(x) for x in (rule.match_extension, rule.match_source, rule.match_severity))
        matched.append((rule.priority, -specificity, rule.rule_id, rule))

    if not matched:
        return RoutingDecision(target=RoutingTarget.CASE_MGMT.value,
                               reason="Fallback: no explicit routing rule matched.")

    matched.sort(key=lambda m: (m[0], m[1], m[2]))
    rule = matched[0][3]
    return RoutingDecision(target=rule.target_tool,
                           reason=rule.description or f"Matched rule {rule.rule_id}",
                           rule_id=rule.rule_id, technique_id=rule.technique_id)
