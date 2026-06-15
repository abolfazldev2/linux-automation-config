import logging
import subprocess
from prompt_toolkit.shortcuts import radiolist_dialog, message_dialog
from utils import require_root , save_nft_rules
from validation import valid_interface, valid_port, valid_ipv4
from tui_widgets import show_scrollable_text
from nft_delete import delete_rule


# ================= BASE =================

def ensure_base_ruleset():
    """Ensure base nftables table and chains exist."""
    subprocess.run(
        ["nft", "add", "table", "inet", "automation"],
        capture_output=True, text=True
    )

    subprocess.run(
        [
            "nft", "add", "chain", "inet", "automation", "input",
            "{", "type", "filter", "hook", "input",
            "priority", "0", ";", "policy", "accept", ";", "}"
        ],
        capture_output=True, text=True
    )

    subprocess.run(
        [
            "nft", "add", "chain", "inet", "automation", "output",
            "{", "type", "filter", "hook", "output",
            "priority", "0", ";", "policy", "accept", ";", "}"
        ],
        capture_output=True, text=True
    )

    result = subprocess.run(
        ["nft", "list", "chain", "inet", "automation", "prerouting"],
        capture_output=True, text=True
    )

    if result.returncode != 0:
        subprocess.run(
            [
                "nft", "add", "chain", "inet", "automation", "prerouting",
                "{", "type", "nat", "hook", "prerouting",
                "priority", "dstnat", ";", "}"
            ],
            capture_output=True, text=True
        )


def ensure_nat_chain():
    """Ensure NAT postrouting chain exists."""
    subprocess.run(
        [
            "nft", "add", "chain", "inet", "automation", "postrouting",
            "{", "type", "nat", "hook", "postrouting",
            "priority", "srcnat", ";", "}"
        ],
        capture_output=True, text=True
    )


# ================= MENU =================

def nftables_menu():
    """Phase 2 main nftables menu."""
    logging.info("Entered Phase 2: nftables")

    while True:
        choice = radiolist_dialog(
            title="nftables",
            text="Select operation:",
            values=[
                ("show", "Show rules"),
                ("fw", "Firewall rules"),
                ("nat", "NAT rules"),
                ("back", "Back"),
            ],
        ).run()

        if choice == "show":
            show_rules()
        elif choice == "fw":
            firewall_menu()
        elif choice == "nat":
            nat_menu()
        else:
            return


# ================= SHOW RULES =================

def show_rules():
    """Show current nftables ruleset."""
    result = subprocess.run(
        ["nft", "list", "ruleset"],
        capture_output=True, text=True
    )

    if result.returncode != 0:
        message_dialog(title="Error", text="Failed to read nftables ruleset.").run()
        return

    output = result.stdout.replace("\t", "  ").strip() or "No rules found."
    show_scrollable_text("nftables ruleset", output)


# ================= FIREWALL =================

def firewall_menu():
    """Firewall rules menu."""
    choice = radiolist_dialog(
        title="Firewall rules",
        text="Select firewall rule template:",
        values=[
            ("state", "Connection state rule"),
            ("port", "Port-based rule (TCP / UDP)"),
            ("icmp", "ICMP rule"),
            ("back", "Back"),
        ],
    ).run()

    if choice == "state":
        fw_state_rule()
    elif choice == "port":
        fw_port_rule()
    elif choice == "icmp":
        fw_icmp_rule()


# ---------- STATE ----------

def fw_state_rule():
    """State-based firewall rule menu."""
    choice = radiolist_dialog(
        title="Connection state rule",
        text="Select operation:",
        values=[
            ("temp", "Temporary rule"),
            ("perm", "Permanent rule"),
            ("del_temp", "Delete temporary rule"),
            ("del_perm", "Delete permanent rule"),
            ("back", "Back"),
        ],
    ).run()

    if choice == "temp":
        fw_state_apply(permanent=False)
    elif choice == "perm":
        fw_state_apply(permanent=True)
    elif choice == "del_temp":
        delete_rule("input", "State firewall rule", permanent=False)
    elif choice == "del_perm":
        delete_rule("input", "State firewall rule", permanent=True)


def fw_state_apply(permanent: bool):
    """Apply state-based firewall rule."""
    if not require_root():
        return

    ensure_base_ruleset()

    direction = radiolist_dialog(
        title="Direction",
        text="Select direction:",
        values=[("input", "Input"), ("output", "Output")],
    ).run()

    state = radiolist_dialog(
        title="State",
        text="Select connection state:",
        values=[
            ("new", "new"),
            ("established", "established"),
            ("related", "related"),
            ("invalid", "invalid"),
        ],
    ).run()

    action = radiolist_dialog(
        title="Action",
        text="Select action:",
        values=[("accept", "accept"), ("drop", "drop"), ("reject", "reject")],
    ).run()

    if not direction or not state or not action:
        return

    result = subprocess.run(
        ["nft", "add", "rule", "inet", "automation", direction,
         "ct", "state", state, action],
        capture_output=True, text=True
    )

    if result.returncode != 0:
        message_dialog(title="Error", text="Failed to apply state rule.").run()
        return

    if permanent:
        save_nft_rules()

    message_dialog(title="Success", text="State rule applied.").run()


# ---------- PORT ----------

def fw_port_rule():
    """Port-based firewall rule menu."""
    choice = radiolist_dialog(
        title="Port-based rule",
        text="Select operation:",
        values=[
            ("temp", "Temporary rule"),
            ("perm", "Permanent rule"),
            ("del_temp", "Delete temporary rule"),
            ("del_perm", "Delete permanent rule"),
            ("back", "Back"),
        ],
    ).run()

    if choice == "temp":
        fw_port_apply(permanent=False)
    elif choice == "perm":
        fw_port_apply(permanent=True)
    elif choice == "del_temp":
        delete_rule("input", "Port firewall rule", permanent=False)
    elif choice == "del_perm":
        delete_rule("input", "Port firewall rule", permanent=True)


def fw_port_apply(permanent: bool):
    """Apply port-based firewall rule."""
    if not require_root():
        return

    ensure_base_ruleset()

    direction = radiolist_dialog(
        title="Direction",
        text="Select direction:",
        values=[("input", "Input"), ("output", "Output")],
    ).run()

    proto = radiolist_dialog(
        title="Protocol",
        text="Select protocol:",
        values=[("tcp", "TCP"), ("udp", "UDP")],
    ).run()

    action = radiolist_dialog(
        title="Action",
        text="Select action:",
        values=[("accept", "accept"), ("drop", "drop"), ("reject", "reject")],
    ).run()

    if not direction or not proto or not action:
        return

    iface = input("Interface name: ").strip()
    if not valid_interface(iface):
        message_dialog(title="Error", text="Invalid interface name.").run()
        return

    port = input("Port (1-65535): ").strip()
    if not valid_port(port):
        message_dialog(title="Error", text="Invalid port.").run()
        return

    result = subprocess.run(
        [
            "nft", "add", "rule",
            "inet", "automation", direction,
            "iifname" if direction == "input" else "oifname", iface,
            proto, "dport", port,
            "ct", "state", "new",
            action,
        ],
        capture_output=True, text=True
    )

    if result.returncode != 0:
        message_dialog(title="Error", text="Failed to apply port rule.").run()
        return

    if permanent:
        save_nft_rules()

    message_dialog(title="Success", text="Port rule applied.").run()


# ---------- ICMP ----------

def fw_icmp_rule():
    """ICMP firewall rule menu."""
    choice = radiolist_dialog(
        title="ICMP rule",
        text="Select operation:",
        values=[
            ("temp", "Temporary rule"),
            ("perm", "Permanent rule"),
            ("del_temp", "Delete temporary rule"),
            ("del_perm", "Delete permanent rule"),
            ("back", "Back"),
        ],
    ).run()

    if choice == "temp":
        fw_icmp_apply(permanent=False)
    elif choice == "perm":
        fw_icmp_apply(permanent=True)
    elif choice == "del_temp":
        delete_rule("input", "ICMP firewall rule", permanent=False)
    elif choice == "del_perm":
        delete_rule("input", "ICMP firewall rule", permanent=True)


def fw_icmp_apply(permanent: bool):
    """Apply ICMP firewall rule."""
    if not require_root():
        return

    ensure_base_ruleset()

    direction = radiolist_dialog(
        title="Direction",
        text="Select direction:",
        values=[("input", "Input"), ("output", "Output")],
    ).run()

    action = radiolist_dialog(
        title="Action",
        text="Select action:",
        values=[("accept", "accept"), ("drop", "drop"), ("reject", "reject")],
    ).run()

    if not direction or not action:
        return

    iface = input("Interface name: ").strip()
    if not valid_interface(iface):
        message_dialog(title="Error", text="Invalid interface name.").run()
        return

    result = subprocess.run(
        [
            "nft", "add", "rule",
            "inet", "automation", direction,
            "iifname" if direction == "input" else "oifname", iface,
            "ip", "protocol", "icmp",
            action,
        ],
        capture_output=True, text=True
    )

    if result.returncode != 0:
        message_dialog(title="Error", text="Failed to apply ICMP rule.").run()
        return

    if permanent:
        save_nft_rules()

    message_dialog(title="Success", text="ICMP rule applied.").run()


# ================= NAT =================

def nat_menu():
    """NAT rules menu."""
    choice = radiolist_dialog(
        title="NAT rules",
        text="Select NAT rule:",
        values=[
            ("masq", "Masquerade"),
            ("dnat", "Port forwarding (DNAT)"),
            ("back", "Back"),
        ],
    ).run()

    if choice == "masq":
        nat_masquerade()
    elif choice == "dnat":
        nat_dnat()

def nat_masquerade():
    """MASQUERADE NAT menu (permanent only)."""
    choice = radiolist_dialog(
        title="Masquerade",
        text="Select operation:",
        values=[
            ("add", "Add MASQUERADE"),
            ("del", "Delete MASQUERADE"),
            ("back", "Back"),
        ],
    ).run()

    if choice == "add":
        nat_masquerade_apply()
    elif choice == "del":
        delete_rule("postrouting", "MASQUERADE rule", permanent=True)



def nat_masquerade_apply():
    """Apply MASQUERADE NAT rule."""
    if not require_root():
        return

    ensure_base_ruleset()
    ensure_nat_chain()

    iface = input("Outgoing interface name: ").strip()
    if not valid_interface(iface):
        message_dialog(title="Error", text="Invalid interface name.").run()
        return

    result = subprocess.run(
        ["nft", "add", "rule", "inet", "automation", "postrouting", "oifname", iface, "masquerade"],
        capture_output=True, text=True
    )

    if result.returncode != 0:
        message_dialog(title="Error", text="Failed to apply MASQUERADE rule.").run()
        return

    save_nft_rules()
    message_dialog(title="Success", text="MASQUERADE rule applied.").run()


def nat_dnat():
    """DNAT (port forwarding) menu."""
    choice = radiolist_dialog(
        title="DNAT",
        text="Select DNAT operation:",
        values=[
            ("temp", "Temporary DNAT"),
            ("perm", "Permanent DNAT"),
            ("del_temp", "Delete temporary DNAT"),
            ("del_perm", "Delete permanent DNAT"),
            ("back", "Back"),
        ],
    ).run()

    if choice == "temp":
        nat_dnat_apply(permanent=False)
    elif choice == "perm":
        nat_dnat_apply(permanent=True)
    elif choice == "del_temp":
        delete_rule("prerouting", "DNAT rule", permanent=False)
    elif choice == "del_perm":
        delete_rule("prerouting", "DNAT rule", permanent=True)


def nat_dnat_apply(permanent: bool):
    """Apply DNAT rule."""
    if not require_root():
        return

    ensure_base_ruleset()

    proto = radiolist_dialog(
        title="Protocol",
        text="Select protocol:",
        values=[("tcp", "TCP"), ("udp", "UDP")],
    ).run()

    if not proto:
        return

    iface = input("Incoming interface (WAN): ").strip()
    if not valid_interface(iface):
        message_dialog(title="Error", text="Invalid interface name.").run()
        return

    ext_port = input("External port: ").strip()
    if not valid_port(ext_port):
        message_dialog(title="Error", text="Invalid external port.").run()
        return

    dst_ip = input("Internal destination IP: ").strip()
    if not valid_ipv4(dst_ip):
        message_dialog(title="Error", text="Invalid internal IP address.").run()
        return

    dst_port = input("Internal destination port: ").strip()
    if not valid_port(dst_port):
        message_dialog(title="Error", text="Invalid internal port.").run()
        return

    result = subprocess.run(
        [
            "nft", "add", "rule",
            "inet", "automation", "prerouting",
            "iifname", iface,
            proto, "dport", ext_port,
            "dnat", "ip", "to", f"{dst_ip}:{dst_port}",
        ],
        capture_output=True, text=True
    )

    if result.returncode != 0:
        message_dialog(title="Error", text="Failed to apply DNAT rule.").run()
        return

    if permanent:
        save_nft_rules()

    message_dialog(title="Success", text="DNAT rule applied.").run()
