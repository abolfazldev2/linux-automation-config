from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional

@dataclass
class ActionSpec:
    name: str
    description: str
    required: List[str]
    optional: List[str]
    risk: str  # "low" | "medium" | "high"
    planner: Callable[[Dict[str, Any], str], Any]

# Planner implementations live in agent/planner.py
from agent.planner import (
    plan_set_dns, plan_set_ip_static, plan_set_ip_dhcp, plan_set_gateway,
    plan_enable_interface, plan_disable_interface, plan_show_network_status,
    plan_enable_firewall, plan_disable_firewall, plan_add_firewall_rule,
    plan_remove_firewall_rule, plan_enable_nat, plan_disable_nat,
    plan_reset_firewall, plan_show_firewall_status,
    plan_create_ovs_bridge, plan_delete_ovs_bridge, plan_add_ovs_port,
    plan_remove_ovs_port, plan_set_ovs_vlan, plan_show_ovs_status,
    plan_show_system_status, plan_show_interface_status, plan_show_logs,
)

ACTION_REGISTRY: Dict[str, ActionSpec] = {
    # -------- Phase 1: Network --------
    "set_dns": ActionSpec("set_dns", "Set DNS on interface", ["dns"], ["interface", "scope"], "low", plan_set_dns),
    "set_ip_static": ActionSpec("set_ip_static", "Set static IPv4", ["ip", "prefix"], ["interface"], "medium", plan_set_ip_static),
    "set_ip_dhcp": ActionSpec("set_ip_dhcp", "Enable DHCP on interface", [], ["interface"], "medium", plan_set_ip_dhcp),
    "set_gateway": ActionSpec("set_gateway", "Set IPv4 gateway", ["gateway"], ["interface"], "medium", plan_set_gateway),
    "enable_interface": ActionSpec("enable_interface", "Bring interface up", [], ["interface"], "low", plan_enable_interface),
    "disable_interface": ActionSpec("disable_interface", "Bring interface down", [], ["interface"], "medium", plan_disable_interface),
    "show_network_status": ActionSpec("show_network_status", "Show network status", [], ["interface"], "low", plan_show_network_status),

    # -------- Phase 2: nftables --------
    "enable_firewall": ActionSpec("enable_firewall", "Enable nftables service", [], [], "medium", plan_enable_firewall),
    "disable_firewall": ActionSpec("disable_firewall", "Disable nftables service", [], [], "high", plan_disable_firewall),
    "add_firewall_rule": ActionSpec("add_firewall_rule", "Add simple allow/deny rule", ["direction", "protocol", "port", "policy"], ["source"], "high", plan_add_firewall_rule),
    "remove_firewall_rule": ActionSpec("remove_firewall_rule", "Remove rule by handle", ["family", "table", "chain", "handle"], [], "high", plan_remove_firewall_rule),
    "enable_nat": ActionSpec("enable_nat", "Enable basic NAT masquerade", ["out_interface"], ["subnet"], "high", plan_enable_nat),
    "disable_nat": ActionSpec("disable_nat", "Disable NAT table", [], [], "high", plan_disable_nat),
    "reset_firewall": ActionSpec("reset_firewall", "Flush ruleset (DANGEROUS)", [], [], "high", plan_reset_firewall),
    "show_firewall_status": ActionSpec("show_firewall_status", "Show nft ruleset", [], [], "low", plan_show_firewall_status),

    # -------- Phase 3: OVS --------
    "create_ovs_bridge": ActionSpec("create_ovs_bridge", "Create OVS bridge", ["bridge"], [], "medium", plan_create_ovs_bridge),
    "delete_ovs_bridge": ActionSpec("delete_ovs_bridge", "Delete OVS bridge", ["bridge"], [], "high", plan_delete_ovs_bridge),
    "add_ovs_port": ActionSpec("add_ovs_port", "Add port to OVS bridge", ["bridge", "port"], [], "medium", plan_add_ovs_port),
    "remove_ovs_port": ActionSpec("remove_ovs_port", "Remove port from OVS bridge", ["bridge", "port"], [], "high", plan_remove_ovs_port),
    "set_ovs_vlan": ActionSpec("set_ovs_vlan", "Set VLAN tag on port", ["port", "vlan"], [], "medium", plan_set_ovs_vlan),
    "show_ovs_status": ActionSpec("show_ovs_status", "Show OVS status", [], [], "low", plan_show_ovs_status),

    # -------- Phase 4: Monitoring --------
    "show_system_status": ActionSpec("show_system_status", "Show system status", [], [], "low", plan_show_system_status),
    "show_interface_status": ActionSpec("show_interface_status", "Show interface details", [], ["interface"], "low", plan_show_interface_status),
    "show_logs": ActionSpec("show_logs", "Show recent logs", ["source"], ["lines"], "low", plan_show_logs),
}
