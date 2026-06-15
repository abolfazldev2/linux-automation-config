import logging
import subprocess
from prompt_toolkit.shortcuts import message_dialog
from utils import require_root
from utils import save_nft_rules


def delete_rule(chain: str, rule_title: str, permanent: bool):
    """
    Delete nftables rule from a given chain using rule handle.
    CLI is used for the operation, TUI is used for feedback.
    """
    if not require_root():
        return

    # List rules with handle
    result = subprocess.run(
        ["nft", "-a", "list", "chain", "inet", "automation", chain],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        logging.error(result.stderr.strip())
        message_dialog(
            title="Error",
            text=f"Failed to retrieve {rule_title} list."
        ).run()
        return

    output = result.stdout.strip()
    if not output:
        message_dialog(
            title="Info",
            text=f"No active {rule_title} found."
        ).run()
        return

    # CLI output (rules + handles together)
    print(f"\n{rule_title}s:\n")
    print(output)
    print()

    handle = input("Enter rule handle to delete: ").strip()
    if not handle.isdigit():
        message_dialog(
            title="Error",
            text="Invalid input.\nPlease enter a numeric rule handle."
        ).run()
        return

    delete = subprocess.run(
        [
            "nft", "delete", "rule",
            "inet", "automation", chain,
            "handle", handle,
        ],
        capture_output=True,
        text=True
    )

    if delete.returncode != 0:
        stderr = (delete.stderr or "").lower()
        logging.error(delete.stderr.strip())

        if "no such" in stderr or "not found" in stderr:
            user_msg = (
                f"The selected {rule_title} was not found.\n"
                "The rule may have already been deleted or the handle is incorrect."
            )
        elif "operation not permitted" in stderr:
            user_msg = "This operation requires root privileges."
        else:
            user_msg = (
                f"Failed to delete {rule_title}.\n"
                "Please check the logs for more details."
            )

        message_dialog(title="Error", text=user_msg).run()
        return

    logging.info(f"{rule_title} deleted (chain={chain}, handle={handle})")

    if permanent:
        save_nft_rules()

    message_dialog(
        title="Success",
        text=f"{rule_title} deleted successfully."
    ).run()
