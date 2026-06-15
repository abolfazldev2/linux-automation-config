import time
import logging
import subprocess
import threading
from prompt_toolkit.application import Application
from prompt_toolkit.layout import Layout
from prompt_toolkit.layout.containers import Window
from prompt_toolkit.formatted_text import ANSI
from prompt_toolkit.layout.controls import FormattedTextControl
from prompt_toolkit.key_binding import KeyBindings
from utils import require_root


# ======================
# Helpers – System stats
# ======================



def read_cpu_times():
    """Read raw CPU idle and total time from /proc/stat."""
    with open("/proc/stat") as f:
        parts = f.readline().split()
    nums = list(map(int, parts[1:]))
    idle = nums[3] + nums[4]  # idle + iowait
    total = sum(nums)
    return idle, total


def get_memory_usage():
    """Return memory usage as 'used / total'."""
    r = subprocess.run(["free", "-m"], capture_output=True, text=True)
    for ln in r.stdout.splitlines():
        if ln.lower().startswith("mem:"):
            parts = ln.split()
            return f"{parts[2]}MB / {parts[1]}MB"
    return "-"


def get_disk_usage():
    """Return disk usage for root filesystem."""
    r = subprocess.run(["df", "-h", "/"], capture_output=True, text=True)
    lines = r.stdout.splitlines()
    if len(lines) >= 2:
        parts = lines[1].split()
        return f"{parts[2]} / {parts[1]} ({parts[4]})"
    return "-"


# ======================
# Helpers – Network
# ======================



def list_interfaces():
    r = subprocess.run(["ls", "/sys/class/net"], capture_output=True, text=True)
    if r.returncode != 0:
        return []
    return sorted(r.stdout.split())


def iface_type(iface: str) -> str:
    if iface.startswith(("veth", "docker", "br", "ovs")):
        return "virtual"
    return "physical"


def iface_state(iface: str) -> str:
    try:
        with open(f"/sys/class/net/{iface}/operstate") as f:
            return f.read().strip().upper()
    except Exception:
        return "UNKNOWN"


def iface_speed(iface: str) -> str:
    try:
        with open(f"/sys/class/net/{iface}/speed") as f:
            return f"{f.read().strip()}Mbps"
    except Exception:
        return "-"


def iface_ipv4(iface: str) -> str:
    r = subprocess.run(
        ["ip", "-4", "addr", "show", iface],
        capture_output=True, text=True
    )
    for ln in r.stdout.splitlines():
        ln = ln.strip()
        if ln.startswith("inet "):
            return ln.split()[1]
    return "-"


def snapshot_iface_stats(iface: str):
    base = f"/sys/class/net/{iface}/statistics"
    try:
        with open(f"{base}/rx_bytes") as f:
            rx_bytes = int(f.read())
        with open(f"{base}/tx_bytes") as f:
            tx_bytes = int(f.read())
        with open(f"{base}/rx_packets") as f:
            rx_pkts = int(f.read())
        with open(f"{base}/tx_packets") as f:
            tx_pkts = int(f.read())
        return rx_bytes, tx_bytes, rx_pkts, tx_pkts
    except Exception:
        return 0, 0, 0, 0


def tcp_udp_stats():
    tcp = subprocess.run(["ss", "-s"], capture_output=True, text=True).stdout
    udp = subprocess.run(["ss", "-u", "-s"], capture_output=True, text=True).stdout
    tcp_line = next((l for l in tcp.splitlines() if l.startswith("TCP:")), "")
    udp_line = next((l for l in udp.splitlines() if l.startswith("UDP:")), "")
    return tcp_line, udp_line

def udp_packet_stats():
    """
    Return (rx_packets, tx_packets) for UDP using /proc/net/snmp
    """
    try:
        with open("/proc/net/snmp") as f:
            lines = f.readlines()

        for i in range(len(lines)):
            if lines[i].startswith("Udp:"):
                headers = lines[i].split()
                values = lines[i + 1].split()
                data = dict(zip(headers, values))
                rx = int(data.get("InDatagrams", 0))
                tx = int(data.get("OutDatagrams", 0))
                return rx, tx
    except Exception:
        pass

    return 0, 0


# ======================
# Dashboard builder
# ======================

def build_dashboard(ifaces, snap_prev, snap_now, dt, updated_at, cpu_usage):
    lines = []

    lines.append("========== Network Monitoring (Real-Time) ==========")
    lines.append(f"Updated: {updated_at}   Refresh: {dt:.1f}s   Exit: ESC")
    lines.append("")

    # ---- System ----
    lines.append("\n[ System ]\n")
    lines.append(f"CPU Usage    : {cpu_usage:.1f} %")
    lines.append(f"Memory Usage : {get_memory_usage()}")
    lines.append(f"Disk Usage   : {get_disk_usage()}")
    lines.append("")
    lines.append("*************************************************************************************************")
    # ---- Interfaces ----
    lines.append("\n[ Interfaces ]\n")
    lines.append(f"{'Name':<16}{'Type':<10}{'State':<8}{'Speed':<10}{'IPv4'}")
    lines.append("-" * 60)
    for i in ifaces:
        lines.append(
            f"{i:<16}"
            f"{iface_type(i):<10}"
            f"{iface_state(i):<8}"
            f"{iface_speed(i):<10}"
            f"{iface_ipv4(i)}"
        )
    lines.append("")
    lines.append("*************************************************************************************************")

    # ---- Traffic ----
    lines.append("\n[ Traffic / Bandwidth ]\n")
    lines.append(
        f"{'Name':<15}"
        f"{'RX(MB)':>10}"
        f"{'TX(MB)':>10}"
        f"{'RX_pkts':>12}"
        f"{'TX_pkts':>12}"
        f"{'RX(B/s)':>12}"
        f"{'TX(B/s)':>12}"
    )
    lines.append("-" * 83)

    for i in ifaces:
        rx0, tx0, rp0, tp0 = snap_prev.get(i, (0, 0, 0, 0))
        rx1, tx1, rp1, tp1 = snap_now.get(i, (0, 0, 0, 0))

        rx_mb = rx1 / (1024 * 1024)
        tx_mb = tx1 / (1024 * 1024)

        rx_rate = (rx1 - rx0) / dt if dt > 0 else 0
        tx_rate = (tx1 - tx0) / dt if dt > 0 else 0

        lines.append(
            f"{i:<15}"
            f"{rx_mb:>10.1f}"
            f"{tx_mb:>10.1f}"
            f"{rp1:>12}"
            f"{tp1:>12}"
            f"{rx_rate:>12.0f}"
            f"{tx_rate:>12.0f}"
        )


    lines.append("")
    lines.append("*************************************************************************************************")

    # ---- Protocols ----

    tcp_line = subprocess.run(["ss", "-s"], capture_output=True, text=True).stdout
    tcp_summary = next(
        (l for l in tcp_line.splitlines() if l.startswith("TCP:")),
        "TCP: -"
    )

    udp_rx, udp_tx = udp_packet_stats()

    lines.append("\n[ Protocols ]\n")
    lines.append(tcp_summary)
    lines.append(f"UDP:   RX {udp_rx} / TX {udp_tx}")


    return "\n".join(lines)


# ======================
# Main real-time menu
# ======================

def monitoring_realtime_dashboard(refresh_sec: float =0.5):
    if not require_root():
        return

    logging.info("Entered Phase 4: Monitoring (Real-Time)")

    ifaces = list_interfaces()
    snap_prev = {i: snapshot_iface_stats(i) for i in ifaces}
    last_ts = time.time()

    prev_idle, prev_total = read_cpu_times()

    kb = KeyBindings()
    control = FormattedTextControl(text=ANSI("Loading..."))
    window = Window(content=control, wrap_lines=False)
    layout = Layout(window)

    stop_event = threading.Event()

    @kb.add("escape")
    def _(event):
        stop_event.set()
        event.app.exit()

    def worker():
        nonlocal snap_prev, last_ts, prev_idle, prev_total, ifaces

        while not stop_event.is_set():
            now = time.time()
            dt = max(0.001, now - last_ts)
            last_ts = now

            cur_idle, cur_total = read_cpu_times()
            idle_delta = cur_idle - prev_idle
            total_delta = cur_total - prev_total
            cpu_usage = (1 - idle_delta / total_delta) * 100 if total_delta > 0 else 0
            prev_idle, prev_total = cur_idle, cur_total

            snap_now = {i: snapshot_iface_stats(i) for i in ifaces}
            text = build_dashboard(
                ifaces,
                snap_prev,
                snap_now,
                dt,
                time.strftime("%H:%M:%S"),
                cpu_usage
            )
            snap_prev = snap_now

            control.text = ANSI(text)
            app.invalidate()
            time.sleep(refresh_sec)

    app = Application(layout=layout, key_bindings=kb, full_screen=True)
    threading.Thread(target=worker, daemon=True).start()
    app.run()
    stop_event.set()


def monitoring_menu():
    monitoring_realtime_dashboard(refresh_sec=0.5)



