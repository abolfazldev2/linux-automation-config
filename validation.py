import ipaddress
import re
import subprocess


def valid_interface(name: str) -> bool:
    """Check if interface exists on system."""
    return subprocess.run(
        ["ip", "link", "show", name],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    ).returncode == 0


def valid_ipv4(value: str) -> bool:
    """Validate IPv4 address."""
    try:
        ipaddress.IPv4Address(value)
        return True
    except ValueError:
        return False


def valid_ipv4_cidr(value: str) -> bool:
    """Validate IPv4 address with CIDR."""
    try:
        ipaddress.IPv4Interface(value)
        return True
    except ValueError:
        return False


def valid_port(value: str) -> bool:
    """Validate TCP/UDP port range 1-65535."""
    try:
        p = int(value)
        return 1 <= p <= 65535
    except ValueError:
        return False



def valid_network(value: str) -> bool:
    """Validate IPv4 network with CIDR."""
    try:
        ipaddress.IPv4Network(value, strict=False)
        return True
    except ValueError:
        return False


def valid_hostname(name: str) -> bool:
    """Validate hostname format."""
    if len(name) > 253:
        return False
    return re.match(r"^[a-zA-Z0-9][a-zA-Z0-9\-\.]*$", name) is not None

