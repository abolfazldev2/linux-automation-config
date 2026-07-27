import subprocess
import logging

from prompt_toolkit.shortcuts import (
    input_dialog,
    yes_no_dialog,
    message_dialog,
)

from utils import require_root


def install_package():
    """Install a package using apt."""

    if not require_root():
        return

    package = input_dialog(
        title="Install Package",
        text="Enter package name:",
    ).run()

    if not package:
        return

    confirm = yes_no_dialog(
        title="Confirmation",
        text=f"Install '{package}' ?",
    ).run()

    if not confirm:
        return

    logging.info(f"Installing package: {package}")

    result = subprocess.run(
        ["apt", "install", "-y", package],
        capture_output=True,
        text=True,
    )

    if result.returncode == 0:
        logging.info(f"{package} installed successfully")

        message_dialog(
            title="Success",
            text=f"{package} installed successfully.",
        ).run()

    else:
        logging.error(result.stderr)

        message_dialog(
            title="Installation Failed",
            text=result.stderr,
        ).run()