import subprocess
import logging

from prompt_toolkit.shortcuts import message_dialog
from tui_widgets import show_scrollable_text


def installed_packages():
    """Show installed packages in a clean format."""

    logging.info("Listing installed packages")

    result = subprocess.run(
        ["dpkg-query", "-W", "-f=${Package}\t${Version}\n"],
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

    packages = []

    for line in result.stdout.splitlines():
        if "\t" not in line:
            continue

        package, version = line.split("\t", 1)
        packages.append((package, version))

    packages.sort(key=lambda x: x[0].lower())

    output = []
    output.append("Installed Packages")
    output.append("=" * 60)
    output.append("")
    output.append(f"{'Package':<35}Version")
    output.append("-" * 60)

    for package, version in packages:
        output.append(f"{package:<35}{version}")

    output.append("")
    output.append("=" * 60)
    output.append(f"Total Installed Packages : {len(packages)}")

    show_scrollable_text(
        title="Installed Packages",
        text="\n".join(output),
    )