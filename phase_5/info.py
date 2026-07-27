import subprocess
import logging

from prompt_toolkit.shortcuts import (
    input_dialog,
    message_dialog,
)

from tui_widgets import show_scrollable_text


def package_info():
    """Show detailed package information."""

    package = input_dialog(
        title="Package Information",
        text="Enter package name:",
    ).run()

    if not package:
        return

    logging.info(f"Showing information for package: {package}")

    result = subprocess.run(
        ["apt-cache", "show", package],
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        logging.error(result.stderr)

        message_dialog(
            title="Error",
            text=result.stderr,
        ).run()
        return

    output = result.stdout.strip()

    if not output:
        message_dialog(
            title="Package Not Found",
            text=f"No information found for '{package}'.",
        ).run()
        return

    show_scrollable_text(
        title=f"Package Information ({package})",
        text=output,
    )