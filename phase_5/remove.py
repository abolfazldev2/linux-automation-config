import subprocess
import logging

from prompt_toolkit.shortcuts import (
    input_dialog,
    yes_no_dialog,
    message_dialog,
)

from utils import require_root


def remove_package():
    """Remove an installed package."""

    if not require_root():
        return

    package = input_dialog(
        title="Remove Package",
        text="Enter package name:",
    ).run()

    if not package:
        return

    confirm = yes_no_dialog(
        title="Confirmation",
        text=f"Remove '{package}' ?",
    ).run()

    if not confirm:
        return

    logging.info(f"Removing package: {package}")

    result = subprocess.run(
        ["apt", "remove", "-y", package],
        capture_output=True,
        text=True,
    )

    if result.returncode == 0:
        logging.info(f"{package} removed successfully")

        message_dialog(
            title="Success",
            text=f"{package} removed successfully.",
        ).run()

    else:
        logging.error(result.stderr)

        message_dialog(
            title="Remove Failed",
            text=result.stderr,
        ).run()