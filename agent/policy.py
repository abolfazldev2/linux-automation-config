from dataclasses import dataclass
from agent.action_registry import ACTION_REGISTRY

@dataclass
class PolicyResult:
    allowed: bool
    reason: str = ""

def check_policy(intent: dict) -> PolicyResult:
    action = intent.get("action")

    # Model-level deny is respected but not trusted for allow decisions
    if action == "deny":
        return PolicyResult(False, intent.get("reason", "Denied by model"))

    if action not in ACTION_REGISTRY:
        return PolicyResult(False, "Unknown action (not registered)")

    return PolicyResult(True)
