import logging
import subprocess
from prompt_toolkit.shortcuts import radiolist_dialog, message_dialog

from utils import require_root
from validation import valid_interface, valid_ipv4_cidr
from tui_widgets import show_scrollable_text
from interface_selector import select_interface
from tui_dialogs import text_input


def _run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def _ovs_ready():
    r = _run(["sh", "-c", "command -v ovs-vsctl"])
    if r.returncode != 0:
        message_dialog(title="Error", text="Open vSwitch is not installed.").run()
        return False
    return True


def _bridge_exists(br: str) -> bool:
    r = _run(["ovs-vsctl", "br-exists", br])
    return r.returncode == 0


def _port_exists(port: str) -> bool:
    r = _run(["ovs-vsctl", "list", "port", port])
    return r.returncode == 0


def _iface_exists(iface: str) -> bool:
    r = _run(["ip", "link", "show", iface])
    return r.returncode == 0


# ================= MAIN MENU =================

def ovs_menu():
    logging.info("Entered Phase 3: OVS")

    while True:
        choice = radiolist_dialog(
            title="Manage OVS",
            text="Select operation:",
            values=[
                ("show", "Show bridges"),
                ("bridge", "Bridge management"),
                ("port", "Port management"),
                ("vlan", "VLAN port mode (Access / Trunk)"),
                ("vlan_ip", "VLAN interface management"),
                ("back", "Back"),
            ],
        ).run()

        if choice == "show":
            ovs_show_bridges()
        elif choice == "bridge":
            ovs_bridge_menu()
        elif choice == "port":
            ovs_port_menu()
        elif choice == "vlan":
            ovs_vlan_menu()
        elif choice == "vlan_ip":
            ovs_vlan_ip_menu()
        else:
            return


# ================= SHOW =================

def ovs_show_bridges():
    if not require_root() or not _ovs_ready():
        return

    r = _run(["ovs-vsctl", "list-br"])
    if r.returncode != 0:
        message_dialog(title="Error", text=r.stderr).run()
        return

    show_scrollable_text("OVS Bridges", r.stdout.strip() or "No bridges found.")


# ================= BRIDGE =================

def ovs_bridge_menu():
    choice = radiolist_dialog(
        title="Bridge management",
        text="Select operation:",
        values=[
            ("create", "Create bridge"),
            ("delete", "Delete bridge"),
            ("back", "Back"),
        ],
    ).run()

    if choice == "create":
        ovs_bridge_create()
    elif choice == "delete":
        ovs_bridge_delete()


def ovs_bridge_create():
    if not require_root() or not _ovs_ready():
        return

    br = text_input(
        title="Bridge",
        text="Enter Bridge Name:",
    )

    if not br:
        return

    br = br.strip()

    r = _run(["ovs-vsctl", "add-br", br])
    if r.returncode != 0:
        message_dialog(title="Error", text=r.stderr).run()
        return

    message_dialog(title="Success", text="Bridge created.").run()


def ovs_bridge_delete():
    if not require_root() or not _ovs_ready():
        return

    br = text_input(
        title="Bridge",
        text="Enter Bridge Name to Delete:",
    )

    if not br:
        return

    br = br.strip()

    if not _bridge_exists(br):
        message_dialog(title="Error", text="Bridge does not exist.").run()
        return

    r = _run(["ovs-vsctl", "del-br", br])
    if r.returncode != 0:
        message_dialog(title="Error", text=r.stderr).run()
        return

    message_dialog(title="Success", text="Bridge deleted.").run()


# ================= PORT =================

def ovs_port_menu():
    choice = radiolist_dialog(
        title="Port management",
        text="Select operation:",
        values=[
            ("add", "Add port to bridge"),
            ("del", "Remove port from bridge"),
            ("up", "Enable port"),
            ("down", "Disable port"),
            ("back", "Back"),
        ],
    ).run()

    if choice == "add":
        ovs_port_add()
    elif choice == "del":
        ovs_port_del()
    elif choice == "up":
        ovs_port_state(True)
    elif choice == "down":
        ovs_port_state(False)


def ovs_port_add():
    if not require_root() or not _ovs_ready():
        return

    br = text_input(
        title="Bridge",
        text="Enter Bridge Name:",
    )

    if not br:
        return

    br = br.strip()

    if not _bridge_exists(br):
        message_dialog(title="Error", text="Bridge does not exist.").run()
        return

    iface = select_interface()
    if not valid_interface(iface):
        message_dialog(title="Error", text="Invalid interface.").run()
        return

    r = _run(["ovs-vsctl", "add-port", br, iface])
    if r.returncode != 0:
        message_dialog(title="Error", text=r.stderr).run()
        return

    message_dialog(title="Success", text="Port added.").run()


def ovs_port_del():
    if not require_root() or not _ovs_ready():
        return

    port = text_input(
        title="OVS Port",
        text="Enter Port Name to Remove:",
    )

    if not port:
        return

    port = port.strip()

    if not _port_exists(port):
        message_dialog(title="Error", text="Port does not exist.").run()
        return

    r = _run(["ovs-vsctl", "del-port", port])
    if r.returncode != 0:
        message_dialog(title="Error", text=r.stderr).run()
        return

    message_dialog(title="Success", text="Port removed.").run()


def ovs_port_state(up: bool):
    if not require_root():
        return

    iface = select_interface()
    if not _iface_exists(iface):
        message_dialog(title="Error", text="Interface does not exist.").run()
        return

    r = _run(["ip", "link", "set", iface, "up" if up else "down"])
    if r.returncode != 0:
        message_dialog(title="Error", text=r.stderr).run()
        return

    message_dialog(title="Success", text="Interface state updated.").run()


# ================= VLAN PORT MODE =================

def ovs_vlan_menu():
    choice = radiolist_dialog(
        title="VLAN Port Mode",
        text="Configure VLAN mode on OVS ports:",
        values=[
            ("access", "Set access VLAN on port"),
            ("trunk", "Set trunk VLANs on port"),
            ("back", "Back"),
        ],
    ).run()

    if choice == "access":
        ovs_set_access_vlan()
    elif choice == "trunk":
        ovs_set_trunk_vlan()


def ovs_set_access_vlan():
    if not require_root() or not _ovs_ready():
        return

    port = text_input(
        title="OVS Port",
        text="Enter Ovs Port Name:",
    )

    if not port:
        return

    port = port.strip()

    if not _port_exists(port):
        message_dialog(title="Error", text="Port does not exist.").run()
        return

    vlan = text_input(
        title="VLAN",
        text="Enter VLAN ID (1-4094):",
    )

    if not vlan:
        return

    vlan = vlan.strip()

    if not vlan.isdigit() or not (1 <= int(vlan) <= 4094):
        message_dialog(title="Error", text="Invalid VLAN ID.").run()
        return

    r = _run(["ovs-vsctl", "set", "port", port, f"tag={vlan}"])
    if r.returncode != 0:
        message_dialog(title="Error", text=r.stderr).run()
        return

    message_dialog(title="Success", text="Access VLAN set.").run()


def ovs_set_trunk_vlan():
    if not require_root() or not _ovs_ready():
        return

    port = text_input(
        title="OVS Port",
        text="Enter Port Name:",
    )

    if not port:
        return

    port = port.strip()

    if not _port_exists(port):
        message_dialog(title="Error", text="Port does not exist.").run()
        return

    vlan = text_input(
        title="Allowed VLANs",
        text="Allowed VLANs (comma-separated):",
    )

    if not vlan:
        return

    vlan = vlan.strip()

    try:
        vlan_list = [int(v.strip()) for v in vlans.split(",")]
        if not all(1 <= v <= 4094 for v in vlan_list):
            raise ValueError
    except ValueError:
        message_dialog(title="Error", text="Invalid VLAN list.").run()
        return

    vlan_str = ",".join(str(v) for v in vlan_list)

    r = _run([
        "ovs-vsctl", "set", "port", port,
        "vlan_mode=trunk",
        f"trunks={vlan_str}",
    ])
    if r.returncode != 0:
        message_dialog(title="Error", text=r.stderr).run()
        return

    message_dialog(title="Success", text="Trunk VLANs set.").run()


# ================= VLAN INTERFACE MANAGEMENT =================

def ovs_vlan_ip_menu():
    choice = radiolist_dialog(
        title="VLAN Interface Management",
        text="Manage VLAN interfaces and IP configuration:",
        values=[
            ("create", "Create VLAN interface"),
            ("assign", "Assign IP to VLAN interface"),
            ("del_ip", "Remove IP from VLAN interface"),
            ("delete", "Delete VLAN interface"),
            ("back", "Back"),
                ],
    ).run()

    if choice == "create":
        ovs_vlan_iface_create()
    elif choice == "assign":
        ovs_vlan_iface_set_ip()
    elif choice == "del_ip":
        ovs_vlan_iface_del_ip()
    elif choice == "delete":
        ovs_vlan_iface_delete()


def ovs_vlan_iface_create():
    if not require_root() or not _ovs_ready():
        return

    br = text_input(
        title="Bridge",
        text="Enter Bridge Name:",
    )

    if not br:
        return

    br = br.strip()

    if not _bridge_exists(br):
        message_dialog(title="Error", text="Bridge does not exist.").run()
        return

    vlan = text_input(
        title="VLAN",
        text="Enter VLAN ID (1-4094):",
    )

    if not vlan:
        return

    vlan = vlan.strip()

    if not vlan.isdigit() or not (1 <= int(vlan) <= 4094):
        message_dialog(title="Error", text="Invalid VLAN ID.").run()
        return

    iface = text_input(
        title="VLAN Interface",
        text="Enter VLAN Interface Name:",
    )

    if not iface:
        return

    iface = iface.strip()
    if _iface_exists(iface):
        message_dialog(title="Error", text="Interface already exists.").run()
        return

    r = _run([
        "ovs-vsctl", "add-port", br, iface,
        "--", "set", "interface", iface, "type=internal"
    ])
    if r.returncode != 0:
        message_dialog(title="Error", text=r.stderr).run()
        return

    _run(["ovs-vsctl", "set", "port", iface, f"tag={vlan}"])
    _run(["ip", "link", "set", iface, "up"])

    message_dialog(title="Success", text="VLAN interface created.").run()


def ovs_vlan_iface_set_ip():
    if not require_root():
        return

    iface = text_input(
        title="VLAN Interface",
        text="Enter VLAN Interface Name:",
    )

    if not iface:
        return

    iface = iface.strip()

    if not _iface_exists(iface):
        message_dialog(title="Error", text="VLAN interface does not exist.").run()
        return

    ip_cidr = text_input(
        title="IP Address",
        text="Enter IP/CIDR (e.g. 192.168.15.1/24):",
    )

    if not ip_cidr:
        return

    ip_cidr = ip_cidr.strip()

    if not valid_ipv4_cidr(ip_cidr):
        message_dialog(title="Error", text="Invalid IP/CIDR format.").run()
        return

    r = _run(["ip", "addr", "add", ip_cidr, "dev", iface])
    if r.returncode != 0:
        message_dialog(title="Error", text=r.stderr).run()
        return

    _run(["ip", "link", "set", iface, "up"])
    message_dialog(title="Success", text="IP assigned.").run()


def ovs_vlan_iface_del_ip():
    if not require_root():
        return

    iface = text_input(
        title="VLAN Interface",
        text="Enter VLAN Interface Name:",
    )

    if not iface:
        return

    iface = iface.strip()

    if not _iface_exists(iface):
        message_dialog(title="Error", text="VLAN interface does not exist.").run()
        return

    ip_cidr = text_input(
        title="Remove IP ",
        text="Enter IP/CIDR to Remove:",
    )

    if not ip_cidr:
        return

    ip_cidr = ip_cidr.strip()

    r = _run(["ip", "addr", "del", ip_cidr, "dev", iface])
    if r.returncode != 0:
        message_dialog(title="Error", text=r.stderr).run()
        return

    message_dialog(title="Success", text="IP removed.").run()


def ovs_vlan_iface_delete():
    if not require_root() or not _ovs_ready():
        return


    iface = text_input(
        title="Delete VLAN Interface",
        text="Enter VLAN Interface Name:",
    )

    if not iface:
        return

    iface = iface.strip()

    if not _port_exists(iface):
        message_dialog(title="Error", text="VLAN interface does not exist.").run()
        return

    r = _run(["ovs-vsctl", "del-port", iface])
    if r.returncode != 0:
        message_dialog(title="Error", text=r.stderr).run()
        return

    message_dialog(title="Success", text="VLAN interface deleted.").run()


