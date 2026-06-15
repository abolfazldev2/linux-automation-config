import ipaddress
from typing import Any, Dict
from agent.action_registry import ACTION_REGISTRY

def _is_str(x: Any) -> bool:
    return isinstance(x, str) and len(x.strip()) > 0

def validate_intent(intent: Dict[str, Any]) -> None:
    # Strict action contract prevents prompt injection via extra fields
    action = intent.get("action")
    if action not in ACTION_REGISTRY:
        raise ValueError(f"Unknown action: {action}")

    spec = ACTION_REGISTRY[action]

    for k in spec.required:
        if k not in intent:
            raise ValueError(f"Missing required field: {k}")

    allowed_keys = set(["action"] + spec.required + spec.optional)
    for k in intent.keys():
        if k not in allowed_keys:
            raise ValueError(f"Unexpected field: {k}")

    # Minimal type/format checks per field
    if "interface" in intent and intent["interface"] != "auto" and not _is_str(intent["interface"]):
        raise ValueError("interface must be a non-empty string or 'auto'")

    if action == "set_dns":
        dns = intent["dns"]
        if not isinstance(dns, list) or len(dns) == 0:
            raise ValueError("dns must be a non-empty list")
        for d in dns:
            ipaddress.ip_address(d)

    if action == "set_ip_static":
        ipaddress.ip_address(intent["ip"])
        prefix = int(intent["prefix"])
        if prefix < 1 or prefix > 32:
            raise ValueError("prefix must be 1..32")

    if action == "set_gateway":
        ipaddress.ip_address(intent["gateway"])

    if action == "add_firewall_rule":
        if intent["direction"] not in ("in", "out"):
            raise ValueError("direction must be 'in' or 'out'")
        if intent["protocol"] not in ("tcp", "udp"):
            raise ValueError("protocol must be tcp/udp")
        port = int(intent["port"])
        if port < 1 or port > 65535:
            raise ValueError("port must be 1..65535")
        if intent["policy"] not in ("allow", "deny"):
            raise ValueError("policy must be allow/deny")
        if "source" in intent:
            ipaddress.ip_address(intent["source"])

    if action == "remove_firewall_rule":
        if intent["family"] not in ("ip", "ip6", "inet"):
            raise ValueError("family must be ip/ip6/inet")
        for key in ("table", "chain"):
            if not _is_str(intent[key]):
                raise ValueError(f"{key} must be a non-empty string")
        handle = int(intent["handle"])
        if handle <= 0:
            raise ValueError("handle must be positive")

    if action in ("enable_nat",):
        if not _is_str(intent["out_interface"]):
            raise ValueError("out_interface must be non-empty string")
        if "subnet" in intent:
            ipaddress.ip_network(intent["subnet"], strict=False)

    if action in ("create_ovs_bridge", "delete_ovs_bridge"):
        if not _is_str(intent["bridge"]):
            raise ValueError("bridge must be non-empty string")

    if action in ("add_ovs_port", "remove_ovs_port"):
        if not _is_str(intent["bridge"]) or not _is_str(intent["port"]):
            raise ValueError("bridge/port must be non-empty string")

    if action == "set_ovs_vlan":
        if not _is_str(intent["port"]):
            raise ValueError("port must be non-empty string")
        vlan = int(intent["vlan"])
        if vlan < 1 or vlan > 4094:
            raise ValueError("vlan must be 1..4094")

    if action == "show_logs":
        if intent["source"] not in ("syslog", "journal", "agent"):
            raise ValueError("source must be syslog/journal/agent")
        if "lines" in intent:
            lines = int(intent["lines"])
            if lines < 1 or lines > 500:
                raise ValueError("lines must be 1..500")
