import subprocess
import logging

from prompt_toolkit.shortcuts import (
    input_dialog,
    message_dialog,
)

from tui_widgets import show_scrollable_text


def search_package():
    """Search package in apt repositories."""

    package = input_dialog(
        title="Search Package",
        text="Enter package name:",
    ).run()

    if not package:
        return

    logging.info(f"Searching package: {package}")

    result = subprocess.run(
        ["apt", "search", package],
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        logging.error(result.stderr)

        message_dialog(
            title="Search Failed",
            text=result.stderr,
        ).run()
        return

    output = result.stdout.strip()

    if not output:
        message_dialog(
            title="No Result",
            text=f"No package found for '{package}'.",
        ).run()
        return

    show_scrollable_text(
        title=f"Search Result ({package})",
        text=output,
    )