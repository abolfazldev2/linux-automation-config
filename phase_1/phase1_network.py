import logging
import subprocess
from prompt_toolkit.shortcuts import radiolist_dialog, message_dialog
from utils import require_root
import os
import subprocess
from interface_selector import select_interface
from tui_dialogs import text_input
from prompt_toolkit.shortcuts import radiolist_dialog, message_dialog
from validation import (
    valid_interface,
    valid_ipv4,
    valid_ipv4_cidr,
    valid_network,
    valid_hostname,
)


def require_root():
    """Ensure script runs with root privileges."""
    if os.geteuid() != 0:
        message_dialog(
            title="Permission Error",
            text="This operation requires root privileges."
        ).run()
        return False
    return True


def run_cmd(cmd, success_msg, error_hint):
    """Run system command and return result for TUI."""
    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        if result.stderr:
            logging.error(result.stderr.strip())
        return False, error_hint

    if success_msg:
        logging.info(success_msg)
    return True, None


def get_connection_by_interface(interface):
    """Map interface name to NetworkManager connection."""
    result = subprocess.run(
        ["nmcli", "-t", "-f", "NAME,DEVICE", "connection", "show"],
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        return None

    for line in result.stdout.splitlines():
        name, device = line.split(":", 1)
        if device == interface:
            return name
    return None


# ================= MAIN MENU =================

def network_menu():
    """Phase 1 main menu."""
    logging.info("Entered Network Configuration")

    while True:
        choice = radiolist_dialog(
            title="Network Configuration",
            text="Select operation:",
            values=[
                ("dns", "DNS Configuration"),
                ("ip", "IP Configuration"),
                ("route", "Route Management"),
                ("hostname", "Hostname Configuration"),
                ("back", "Back"),
            ],
        ).run()

        if choice == "dns":
            dns_menu()
        elif choice == "ip":
            ip_menu()
        elif choice == "route":
            route_menu()
        elif choice == "hostname":
            hostname_menu()
        else:
            return


# ================= DNS =================

def dns_menu():
    """DNS configuration menu."""
    choice = radiolist_dialog(
        title="DNS Configuration",
        text="Select mode:",
        values=[
            ("temp", "Temporary DNS"),
            ("perm", "Permanent DNS"),
            ("back", "Back"),
        ],
    ).run()

    if choice == "temp":
        dns_temp_add()
    elif choice == "perm":
        dns_perm_add()


def dns_temp_add():
    """Apply temporary DNS."""
    if not require_root():
        return

    iface = select_interface()
    if not valid_interface(iface):
        message_dialog(title="Error", text="Interface does not exist.").run()
        return

    dns = text_input(
        title="DNS Configuration",
        text="Enter DNS Server IP:",
    )

    if not dns:
        return
    dns = dns.strip()

    if not valid_ipv4(dns):
        message_dialog(title="Error", text="Invalid DNS IP address.").run()
        return

    ok, err = run_cmd(
        ["resolvectl", "dns", iface, dns],
        f"Temporary DNS {dns} applied on {iface}",
        "Failed to apply temporary DNS."
    )

    message_dialog(
        title="Success" if ok else "Error",
        text="Temporary DNS applied." if ok else err
    ).run()


def dns_perm_add():
    """Apply permanent DNS."""
    if not require_root():
        return

    iface = select_interface()
    if not valid_interface(iface):
        message_dialog(title="Error", text="Interface does not exist.").run()
        return

    dns = text_input(
        title="DNS Configuration",
        text="Enter DNS Server IP:",
    )

    if not dns:
        return

    dns = dns.strip()

    if not valid_ipv4(dns):
        message_dialog(title="Error", text="Invalid DNS IP address.").run()
        return

    conn = get_connection_by_interface(iface)
    if not conn:
        message_dialog(title="Error", text="No active connection found.").run()
        return

    ok, err = run_cmd(
        ["nmcli", "connection", "modify", conn, "ipv4.dns", dns],
        f"Permanent DNS {dns} set on {conn}",
        "Failed to apply permanent DNS."
    )

    message_dialog(
        title="Success" if ok else "Error",
        text="Permanent DNS applied." if ok else err
    ).run()


# ================= IP =================

def ip_menu():
    """IP configuration menu."""
    choice = radiolist_dialog(
        title="IP Configuration",
        text="Select mode:",
        values=[
            ("dhcp", "DHCP"),
            ("temp", "Static IP (Temporary)"),
            ("perm", "Static IP (Permanent)"),
            ("back", "Back"),
        ],
    ).run()

    if choice == "dhcp":
        ip_dhcp()
    elif choice == "temp":
        ip_static_temp_add()
    elif choice == "perm":
        ip_static_perm_add()


def ip_dhcp():
    """Enable DHCP cleanly."""
    if not require_root():
        return

    iface = select_interface()
    if not valid_interface(iface):
        message_dialog(title="Error", text="Interface does not exist.").run()
        return

    conn = get_connection_by_interface(iface)
    if not conn:
        message_dialog(title="Error", text="No active connection found.").run()
        return

    ok, err = run_cmd(
        [
            "nmcli", "connection", "modify", conn,
            "ipv4.method", "auto",
            "ipv4.addresses", "",
            "ipv4.gateway", "",
            "ipv4.ignore-auto-routes", "no",
            "ipv4.ignore-auto-dns", "no",
        ],
        f"DHCP reset on {conn}",
        "Failed to reset DHCP configuration."
    )
    if not ok:
        message_dialog(title="Error", text=err).run()
        return

    run_cmd(["nmcli", "connection", "down", conn], "", "")
    run_cmd(["nmcli", "connection", "up", conn], "", "")

    message_dialog(title="Success", text="DHCP enabled cleanly.").run()


def ip_static_temp_add():
    """Apply temporary static IP."""
    if not require_root():
        return

    iface = select_interface()
    if not valid_interface(iface):
        message_dialog(title="Error", text="Interface does not exist.").run()
        return

    ip_addr = text_input(
        title="IP Address",
        text="Enter IP Address (e.g. 192.168.1.10/24):",
    )

    if not ip_addr:
        return

    ip_addr = ip_addr.strip()


    if not valid_ipv4_cidr(ip_addr):
        message_dialog(title="Error", text="Invalid IP format. Use CIDR.").run()
        return

    ok, err = run_cmd(
        ["ip", "addr", "add", ip_addr, "dev", iface],
        f"Temporary IP {ip_addr} added on {iface}",
        "Failed to add temporary IP."
    )

    message_dialog(
        title="Success" if ok else "Error",
        text="Temporary IP applied." if ok else err
    ).run()


def ip_static_perm_add():
    """Apply permanent static IP."""
    if not require_root():
        return

    iface = select_interface()
    if not valid_interface(iface):
        message_dialog(title="Error", text="Interface does not exist.").run()
        return

    ip_addr = text_input(
        title="IP Address",
        text="Enter IP Address (e.g. 192.168.1.10/24):",
    )

    if not ip_addr:
        return

    ip_addr = ip_addr.strip()

    if not valid_ipv4_cidr(ip_addr):
        message_dialog(title="Error", text="Invalid IP format. Use CIDR.").run()
        return

    gateway = text_input(
        title="Gateway",
        text="Enter Gateway (optional):",
    )

    if gateway:
        gateway = gateway.strip()
    else:
        gateway = ""


    if gateway and not valid_ipv4(gateway):
        message_dialog(title="Error", text="Invalid gateway IP address.").run()
        return

    conn = get_connection_by_interface(iface)
    if not conn:
        message_dialog(title="Error", text="No active connection found.").run()
        return

    cmd = [
        "nmcli", "connection", "modify", conn,
        "ipv4.method", "manual",
        "ipv4.addresses", ip_addr,
        "ipv4.ignore-auto-routes", "yes",
        "ipv4.ignore-auto-dns", "yes",
    ]
    if gateway:
        cmd.extend(["ipv4.gateway", gateway])

    ok, err = run_cmd(
        cmd,
        f"Permanent IP {ip_addr} configured on {conn}",
        "Failed to configure static IP."
    )

    run_cmd(["nmcli", "connection", "down", conn], "", "")
    run_cmd(["nmcli", "connection", "up", conn], "", "")

    message_dialog(
        title="Success" if ok else "Error",
        text="Permanent static IP applied." if ok else err
    ).run()


# ================= ROUTE =================

def route_menu():
    """Route configuration menu."""
    choice = radiolist_dialog(
        title="Route Management",
        text="Select route operation:",
        values=[
            ("temp", "Temporary Route"),
            ("perm", "Permanent Route"),
            ("temp_del", "Temporary Route - Remove"),
            ("perm_del", "Permanent Route - Remove"),
            ("back", "Back"),
        ],
    ).run()

    if choice == "temp":
        route_temp_add()
    elif choice == "perm":
        route_perm_add()
    elif choice == "temp_del":
        route_temp_del()
    elif choice == "perm_del":
        route_perm_del()


def route_temp_add():
    """Add temporary route."""
    if not require_root():
        return

    iface = select_interface()
    if not valid_interface(iface):
        message_dialog(title="Error", text="Interface does not exist.").run()
        return

    dst = text_input(
        title="Static Route",
        text="Destination Network (e.g. 10.0.0.0/24):",
    )

    if not dst:
        return

    dst = dst.strip()

    if not valid_network(dst):
        message_dialog(title="Error", text="Invalid destination network.").run()
        return

    gw = text_input(
        title="Static Route",
        text="Gateway IP:",
    )

    if not gw:
        return

    gw = gw.strip()

    if not valid_ipv4(gw):
        message_dialog(title="Error", text="Invalid gateway IP.").run()
        return

    ok, err = run_cmd(
        ["ip", "route", "add", dst, "via", gw, "dev", iface],
        f"Temporary route {dst} via {gw} added on {iface}",
        "Failed to add temporary route"
    )

    message_dialog(
        title="Success" if ok else "Error",
        text="Temporary route added." if ok else err
    ).run()


def route_perm_add():
    """Add permanent route."""
    if not require_root():
        return

    iface = select_interface()
    if not valid_interface(iface):
        message_dialog(title="Error", text="Interface does not exist.").run()
        return

    dst = text_input(
        title="Static Route",
        text="Destination Network (e.g. 10.0.0.0/24):",
    )

    if not dst:
        return

    dst = dst.strip()


    if not valid_network(dst):
        message_dialog(title="Error", text="Invalid destination network.").run()
        return

    gw = text_input(
        title="Static Route",
        text="Gateway IP:",
    )

    if not gw:
        return

    gw = gw.strip()

    if not valid_ipv4(gw):
        message_dialog(title="Error", text="Invalid gateway IP.").run()
        return

    conn = get_connection_by_interface(iface)
    if not conn:
        message_dialog(title="Error", text="No active connection found.").run()
        return

    ok, err = run_cmd(
        ["nmcli", "connection", "modify", conn, "+ipv4.routes", f"{dst} {gw}"],
        f"Permanent route {dst} via {gw} added on {conn}",
        "Failed to add permanent route"
    )
    if not ok:
        message_dialog(title="Error", text=err).run()
        return

    run_cmd(["nmcli", "connection", "up", conn], "", "")
    message_dialog(title="Success", text="Permanent route added.").run()


def route_temp_del():
    """Remove temporary route."""
    if not require_root():
        return


    dst = text_input(
        title="Static Route",
        text="Destination Network (e.g. 10.0.0.0/24):",
    )

    if not dst:
        return

    dst = dst.strip()

    if not valid_network(dst):
        message_dialog(title="Error", text="Invalid destination network.").run()
        return

    ok, err = run_cmd(
        ["ip", "route", "del", dst],
        f"Temporary route {dst} removed",
        "Failed to remove temporary route"
    )

    message_dialog(
        title="Success" if ok else "Error",
        text="Temporary route removed." if ok else err
    ).run()


def route_perm_del():
    """Remove permanent route."""
    if not require_root():
        return

    iface = select_interface()
    if not valid_interface(iface):
        message_dialog(title="Error", text="Interface does not exist.").run()
        return

    dst = text_input(
        title="Static Route",
        text="Destination Network (e.g. 10.0.0.0/24):",
    )

    if not dst:
        return

    dst = dst.strip()

    if not valid_network(dst):
        message_dialog(title="Error", text="Invalid destination network.").run()
        return

    gw = text_input(
        title="Static Route",
        text="Gateway IP:",
    )

    if not gw:
        return

    gw = gw.strip()

    if not valid_ipv4(gw):
        message_dialog(title="Error", text="Invalid gateway IP.").run()
        return

    conn = get_connection_by_interface(iface)
    if not conn:
        message_dialog(title="Error", text="No active connection found.").run()
        return

    ok, err = run_cmd(
        ["nmcli", "connection", "modify", conn, "-ipv4.routes", f"{dst} {gw}"],
        f"Permanent route {dst} via {gw} removed from {conn}",
        "Failed to remove permanent route"
    )
    if not ok:
        message_dialog(title="Error", text=err).run()
        return

    run_cmd(["nmcli", "connection", "down", conn], "", "")
    run_cmd(["nmcli", "connection", "up", conn], "", "")
    message_dialog(title="Success", text="Permanent route removed.").run()


# ================= HOSTNAME =================

def hostname_menu():
    """Change system hostname."""
    if not require_root():
        return

    new_hostname = text_input(
        title="Hostname",
        text="Enter New Hostname:",
    )

    if not new_hostname:
        return

    new_hostname = new_hostname.strip()

    if not valid_hostname(new_hostname):
        message_dialog(title="Error", text="Invalid hostname format.").run()
        return

    ok, err = run_cmd(
        ["hostnamectl", "set-hostname", new_hostname],
        f"Hostname changed to {new_hostname}",
        "Failed to change hostname."
    )

    message_dialog(
        title="Success" if ok else "Error",
        text="Hostname changed." if ok else err
    ).run()
