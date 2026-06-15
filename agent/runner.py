import json
import os

from agent.llm_client import interpret
from agent.validator import validate_intent
from agent.policy import check_policy
from agent.action_registry import ACTION_REGISTRY
from agent.executor import run_plan

HIGH_RISK_PHRASE = "I UNDERSTAND"

def _confirm(risk: str) -> bool:
    # High-risk actions require a stronger confirmation
    if risk == "high":
        ans = input(f"Type '{HIGH_RISK_PHRASE}' to continue: ").strip()
        return ans == HIGH_RISK_PHRASE
    ans = input("Do you approve? (yes/no): ").strip().lower()
    return ans in ("y", "yes")

def run_agent():
    token = os.environ.get("PARTCORP_LLM_TOKEN") or input("Access Token: ").strip()
    user_text = input("Enter your request: ").strip()

    raw = interpret(user_text, token)

    try:
        intent = json.loads(raw)
    except Exception:
        print("❌ Invalid LLM output (not JSON):")
        print(raw)
        return

    try:
        validate_intent(intent)
    except Exception as e:
        print("❌ Intent validation failed:", e)
        return

    policy = check_policy(intent)
    if not policy.allowed:
        print("❌ Denied:", policy.reason)
        return

    # Interface must be resolved explicitly via input() when needed
    iface = intent.get("interface")
    if not iface or iface == "auto":
        iface = input("Interface (ens33): ").strip() or "ens33"

    action = intent["action"]
    spec = ACTION_REGISTRY[action]
    plan = spec.planner(intent, iface)

    print("\n--- Execution Plan ---")
    print(plan.summary)
    print("\nCommands:")
    for c in plan.commands:
        print(" ", " ".join(c))

    if not _confirm(spec.risk):
        print("❎ Cancelled")
        return

    if run_plan(plan.commands):
        print("✅ Done")
    else:
        print("❌ Failed")
