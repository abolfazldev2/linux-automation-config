import subprocess

from prompt_toolkit.shortcuts import (
    radiolist_dialog,
    message_dialog,
)


def select_interface():
    """
    Display available network interfaces and return
    the selected interface name.
    """

    result = subprocess.run(
        ["ip", "-br", "addr"],
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        message_dialog(
            title="Error",
            text=result.stderr,
        ).run()
        return None

    interfaces = []

    for line in result.stdout.splitlines():
        fields = line.split()

        if len(fields) < 2:
            continue

        name = fields[0]
        state = fields[1]

        ip = "-"

        if len(fields) >= 3:
            ip = fields[2]

        interfaces.append(
            (
                name,
                f"{name:<15} {state:<8} {ip}"
            )
        )

    choice = radiolist_dialog(
        title="Network Interfaces",
        text="Select an interface:",
        values=interfaces,
    ).run()

    return choice