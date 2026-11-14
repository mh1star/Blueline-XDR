from typing import List, Optional, Dict, Any
from pydantic import BaseModel

class ArtifactInput(BaseModel):
    artifact_id: str
    kind: str  # file, process, connection, registry, event_log
    extension: Optional[str] = None
    source: str
    severity: str  # Low, Medium, High, Critical
    sha256: str

class RoutingRule(BaseModel):
    rule_id: str
    priority: int
    enabled: bool = True
    match_kind: Optional[str] = None
    match_extension: Optional[str] = None
    match_source: Optional[str] = None
    match_severity: Optional[str] = None
    target_tool: str  # e.g., 'misp', 'cortex', 'cyberchef', 'velociraptor', 'case_mgmt'
    technique_id: Optional[str] = None
    description: Optional[str] = None

class RoutingDecision(BaseModel):
    target: str
    reason: str
    rule_id: Optional[str] = None
    technique_id: Optional[str] = None

def evaluate(artifact: ArtifactInput, rules: List[RoutingRule]) -> RoutingDecision:
    """
    Algorithm 3.12: Routing Engine Evaluation Algorithm
    1. Filter: Ignore disabled rules or rules with mismatched criteria.
    2. Specificity: Count number of optional matching criteria.
    3. Sorting: Sort by priority (ascending), then specificity (descending).
    4. Fallback: If no rule matches, default safely to 'case_mgmt'.
    """
    matched = []

    for rule in rules:
        if not rule.enabled:
            continue
        if rule.match_kind and rule.match_kind != artifact.kind:
            continue
        if rule.match_extension and rule.match_extension != artifact.extension:
            continue
        if rule.match_source and rule.match_source != artifact.source:
            continue
        if rule.match_severity and rule.match_severity != artifact.severity:
            continue

        # Calculate Specificity (number of matching specific conditions)
        specificity = sum([
            bool(rule.match_extension),
            bool(rule.match_source),
            bool(rule.match_severity)
        ])
        
        # Priority ascending (lower number = higher priority), specificity descending
        matched.append((rule.priority, -specificity, rule))

    if not matched:
        return RoutingDecision(
            target="case_mgmt",
            reason="Fallback default: No explicit routing rule matched.",
            rule_id=None
        )

    matched.sort(key=lambda item: (item[0], item[1]))
    selected_rule = matched[0][2]

    return RoutingDecision(
        target=selected_rule.target_tool,
        reason=selected_rule.description or f"Matched rule {selected_rule.rule_id}",
        rule_id=selected_rule.rule_id,
        technique_id=selected_rule.technique_id
    )
