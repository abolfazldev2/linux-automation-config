import subprocess
import logging

from prompt_toolkit.shortcuts import (
    yes_no_dialog,
    message_dialog,
)

from tui_widgets import show_scrollable_text
from utils import require_root


def upgrade_packages():
    """Upgrade installed packages."""

    if not require_root():
        return

    confirm = yes_no_dialog(
        title="Upgrade Packages",
        text="Upgrade all installed packages?",
    ).run()

    if not confirm:
        return

    logging.info("Starting package upgrade")

    result = subprocess.run(
        ["apt", "upgrade", "-y"],
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        logging.error(result.stderr)

        message_dialog(
            title="Upgrade Failed",
            text=result.stderr,
        ).run()
        return

    logging.info("Package upgrade completed")

    show_scrollable_text(
        title="Upgrade Result",
        text=result.stdout,
    )