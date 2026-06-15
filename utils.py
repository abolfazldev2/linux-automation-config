# utils.py
import os
from prompt_toolkit.shortcuts import message_dialog
import subprocess
import logging

def require_root():
    """Check for root privileges."""
    if os.geteuid() != 0:
        message_dialog(
            title="Permission Error",
            text="This operation requires root privileges."
        ).run()
        return False
    return True

def save_nft_rules():
    """Persist nftables rules."""
    subprocess.run(
        ["sh", "-c", "nft list ruleset > /etc/nftables.conf"],
        capture_output=True,
        text=True
    )
    logging.info("nftables rules saved permanently")
