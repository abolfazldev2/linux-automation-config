import subprocess
import logging

from prompt_toolkit.shortcuts import (
    yes_no_dialog,
    message_dialog,
)

from tui_widgets import show_scrollable_text
from utils import require_root


def update_repository():
    """Update package repository."""

    if not require_root():
        return

    confirm = yes_no_dialog(
        title="Update Repository",
        text="Update package repository?",
    ).run()

    if not confirm:
        return

    logging.info("Updating package repository")

    result = subprocess.run(
        ["apt", "update"],
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        logging.error(result.stderr)

        message_dialog(
            title="Update Failed",
            text=result.stderr,
        ).run()
        return

    logging.info("Repository updated successfully")

    show_scrollable_text(
        title="Repository Updated",
        text=result.stdout,
    )