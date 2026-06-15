from dataclasses import dataclass
from typing import List, Dict, Any

@dataclass
class Plan:
    summary: str
    commands: List[List[str]]
    risk: str = "low"

def _iface_or_prompt(intent: Dict[str, Any], fallback_iface: str) -> str:
    # Interface must come explicitly from user if not provided
    iface = intent.get("interface")
    if iface and iface != "auto":
        return iface
    return fallback_iface

# -------- Phase 1: Network (nmcli/ip) --------
def plan_set_dns(intent: Dict[str, Any], iface: str) -> Plan:
    iface = _iface_or_prompt(intent, iface)
    dns = " ".join(intent["dns"])
    scope = intent.get("scope", "temporary")
    # We keep it operationally "temporary" by modifying NM runtime and reconnect
    return Plan(
        summary=f"Set DNS on {iface} to {dns} (scope={scope})",
        commands=[
            ["nmcli", "device", "modify", iface, "ipv4.dns", dns],
            ["nmcli", "device", "disconnect", iface],
            ["nmcli", "device", "connect", iface],
        ],
        risk="low",
    )

def plan_set_ip_static(intent: Dict[str, Any], iface: str) -> Plan:
    iface = _iface_or_prompt(intent, iface)
    ip_cidr = f'{intent["ip"]}/{int(intent["prefix"])}'
    # Static config affects connectivity; require confirmation anyway
    return Plan(
        summary=f"Set static IPv4 on {iface} to {ip_cidr}",
        commands=[
            ["nmcli", "con", "mod", iface, "ipv4.addresses", ip_cidr],
            ["nmcli", "con", "mod", iface, "ipv4.method", "manual"],
            ["nmcli", "dev", "disconnect", iface],
            ["nmcli", "dev", "connect", iface],
        ],
        risk="medium",
    )

def plan_set_ip_dhcp(intent: Dict[str, Any], iface: str) -> Plan:
    iface = _iface_or_prompt(intent, iface)
    return Plan(
        summary=f"Enable DHCP on {iface}",
        commands=[
            ["nmcli", "con", "mod", iface, "ipv4.method", "auto"],
            ["nmcli", "dev", "disconnect", iface],
            ["nmcli", "dev", "connect", iface],
        ],
        risk="medium",
    )

def plan_set_gateway(intent: Dict[str, Any], iface: str) -> Plan:
    iface = _iface_or_prompt(intent, iface)
    gw = intent["gateway"]
    return Plan(
        summary=f"Set IPv4 gateway on {iface} to {gw}",
        commands=[
            ["nmcli", "con", "mod", iface, "ipv4.gateway", gw],
            ["nmcli", "dev", "disconnect", iface],
            ["nmcli", "dev", "connect", iface],
        ],
        risk="medium",
    )

def plan_enable_interface(intent: Dict[str, Any], iface: str) -> Plan:
    iface = _iface_or_prompt(intent, iface)
    return Plan(
        summary=f"Bring interface {iface} up",
        commands=[["ip", "link", "set", "dev", iface, "up"]],
        risk="low",
    )

def plan_disable_interface(intent: Dict[str, Any], iface: str) -> Plan:
    iface = _iface_or_prompt(intent, iface)
    return Plan(
        summary=f"Bring interface {iface} down",
        commands=[["ip", "link", "set", "dev", iface, "down"]],
        risk="medium",
    )

def plan_show_network_status(intent: Dict[str, Any], iface: str) -> Plan:
    iface = _iface_or_prompt(intent, iface)
    return Plan(
        summary=f"Show network status (iface={iface})",
        commands=[
            ["ip", "addr", "show", "dev", iface],
            ["ip", "route", "show"],
            ["resolvectl", "status"],
        ],
        risk="low",
    )

# -------- Phase 2: nftables --------
def plan_enable_firewall(intent: Dict[str, Any], iface: str) -> Plan:
    return Plan(
        summary="Enable nftables service",
        commands=[["systemctl", "enable", "--now", "nftables"]],
        risk="medium",
    )

def plan_disable_firewall(intent: Dict[str, Any], iface: str) -> Plan:
    return Plan(
        summary="Disable nftables service (HIGH RISK: reduces security)",
        commands=[["systemctl", "disable", "--now", "nftables"]],
        risk="high",
    )

def plan_show_firewall_status(intent: Dict[str, Any], iface: str) -> Plan:
    return Plan(
        summary="Show nftables ruleset",
        commands=[["nft", "list", "ruleset"]],
        risk="low",
    )

def plan_reset_firewall(intent: Dict[str, Any], iface: str) -> Plan:
    # Flushing ruleset can lock you out; keep it behind strong confirmation
    return Plan(
        summary="Flush entire nftables ruleset (DANGEROUS)",
        commands=[["nft", "flush", "ruleset"]],
        risk="high",
    )

def plan_add_firewall_rule(intent: Dict[str, Any], iface: str) -> Plan:
    # Simple inet filter rules; production rules should be in your phase2 module
    direction = intent["direction"]  # in/out
    proto = intent["protocol"]       # tcp/udp
    port = str(int(intent["port"]))
    policy = intent["policy"]        # allow/deny
    source = intent.get("source")

    family = "inet"
    table = "filter"
    chain = "input" if direction == "in" else "output"
    verdict = "accept" if policy == "allow" else "drop"

    rule = []
    if source:
        rule += ["ip", "saddr", source]
    rule += [proto, "dport", port, verdict]

    return Plan(
        summary=f"Add firewall rule: {chain} {proto} dport {port} => {verdict}",
        commands=[
            ["nft", "add", "table", family, table],
            ["nft", "add", "chain", family, table, chain, "{", "type", "filter", "hook", chain, "priority", "0", ";", "}"],
            ["nft", "add", "rule", family, table, chain] + rule,
            ["nft", "list", "chain", family, table, chain],
        ],
        risk="high",
    )

def plan_remove_firewall_rule(intent: Dict[str, Any], iface: str) -> Plan:
    family = intent["family"]
    table = intent["table"]
    chain = intent["chain"]
    handle = str(int(intent["handle"]))
    return Plan(
        summary=f"Delete firewall rule handle {handle} from {family} {table} {chain}",
        commands=[
            ["nft", "delete", "rule", family, table, chain, "handle", handle],
            ["nft", "list", "chain", family, table, chain],
        ],
        risk="high",
    )

def plan_enable_nat(intent: Dict[str, Any], iface: str) -> Plan:
    out_if = intent["out_interface"]
    subnet = intent.get("subnet", "0.0.0.0/0")
    # Minimal NAT; your phase2 module likely does more correct setup
    return Plan(
        summary=f"Enable NAT masquerade for {subnet} via {out_if} (HIGH RISK)",
        commands=[
            ["nft", "add", "table", "ip", "nat"],
            ["nft", "add", "chain", "ip", "nat", "postrouting", "{", "type", "nat", "hook", "postrouting", "priority", "100", ";", "}"],
            ["nft", "add", "rule", "ip", "nat", "postrouting", "oifname", out_if, "ip", "saddr", subnet, "masquerade"],
            ["nft", "list", "table", "ip", "nat"],
        ],
        risk="high",
    )

def plan_disable_nat(intent: Dict[str, Any], iface: str) -> Plan:
    return Plan(
        summary="Disable NAT by deleting ip nat table (HIGH RISK)",
        commands=[["nft", "delete", "table", "ip", "nat"]],
        risk="high",
    )

# -------- Phase 3: OVS --------
def plan_create_ovs_bridge(intent: Dict[str, Any], iface: str) -> Plan:
    br = intent["bridge"]
    return Plan(
        summary=f"Create OVS bridge {br}",
        commands=[["ovs-vsctl", "add-br", br], ["ovs-vsctl", "show"]],
        risk="medium",
    )

def plan_delete_ovs_bridge(intent: Dict[str, Any], iface: str) -> Plan:
    br = intent["bridge"]
    return Plan(
        summary=f"Delete OVS bridge {br} (HIGH RISK: affects connectivity)",
        commands=[["ovs-vsctl", "del-br", br], ["ovs-vsctl", "show"]],
        risk="high",
    )

def plan_add_ovs_port(intent: Dict[str, Any], iface: str) -> Plan:
    br = intent["bridge"]
    port = intent["port"]
    return Plan(
        summary=f"Add port {port} to bridge {br}",
        commands=[["ovs-vsctl", "add-port", br, port], ["ovs-vsctl", "show"]],
        risk="medium",
    )

def plan_remove_ovs_port(intent: Dict[str, Any], iface: str) -> Plan:
    br = intent["bridge"]
    port = intent["port"]
    return Plan(
        summary=f"Remove port {port} from bridge {br} (HIGH RISK)",
        commands=[["ovs-vsctl", "del-port", br, port], ["ovs-vsctl", "show"]],
        risk="high",
    )

def plan_set_ovs_vlan(intent: Dict[str, Any], iface: str) -> Plan:
    port = intent["port"]
    vlan = str(int(intent["vlan"]))
    return Plan(
        summary=f"Set VLAN tag {vlan} on port {port}",
        commands=[["ovs-vsctl", "set", "port", port, f"tag={vlan}"], ["ovs-vsctl", "show"]],
        risk="medium",
    )

def plan_show_ovs_status(intent: Dict[str, Any], iface: str) -> Plan:
    return Plan(
        summary="Show OVS status",
        commands=[["ovs-vsctl", "show"]],
        risk="low",
    )

# -------- Phase 4: Monitoring --------
def plan_show_system_status(intent: Dict[str, Any], iface: str) -> Plan:
    return Plan(
        summary="Show system status",
        commands=[
            ["uptime"],
            ["free", "-h"],
            ["df", "-h"],
            ["systemctl", "--failed"],
        ],
        risk="low",
    )

def plan_show_interface_status(intent: Dict[str, Any], iface: str) -> Plan:
    iface = _iface_or_prompt(intent, iface)
    return Plan(
        summary=f"Show interface status for {iface}",
        commands=[
            ["ip", "link", "show", "dev", iface],
            ["ip", "addr", "show", "dev", iface],
        ],
        risk="low",
    )

def plan_show_logs(intent: Dict[str, Any], iface: str) -> Plan:
    src = intent["source"]
    lines = str(int(intent.get("lines", 80)))
    if src == "syslog":
        return Plan("Show /var/log/syslog", [["tail", "-n", lines, "/var/log/syslog"]], "low")
    if src == "journal":
        return Plan("Show journal logs", [["journalctl", "-n", lines, "--no-pager"]], "low")
    # "agent" is your own log file if you use it
    return Plan("Show agent logs", [["tail", "-n", lines, "logs/automation.log"]], "low")
