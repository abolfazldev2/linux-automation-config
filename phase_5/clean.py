import subprocess
import logging

from prompt_toolkit.shortcuts import (
    yes_no_dialog,
    message_dialog,
)

from utils import require_root


def clean_package_cache():
    """Clean apt package cache."""

    if not require_root():
        return

    confirm = yes_no_dialog(
        title="Clean Package Cache",
        text="Remove all downloaded package cache?",
    ).run()

    if not confirm:
        return

    logging.info("Cleaning package cache")

    result = subprocess.run(
        ["apt", "clean"],
        capture_output=True,
        text=True,
    )

    if result.returncode == 0:
        logging.info("Package cache cleaned successfully")

        message_dialog(
            title="Success",
            text="Package cache cleaned successfully.",
        ).run()

    else:
        logging.error(result.stderr)

        message_dialog(
            title="Clean Failed",
            text=result.stderr,
        ).run()