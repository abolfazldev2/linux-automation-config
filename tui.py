#!/usr/bin/env python3
import os
import argparse
import logging
from prompt_toolkit.shortcuts import radiolist_dialog , message_dialog
from log import setup_logging
from phase_1.phase1_network import network_menu
from phase_2.phase2_nftables import nftables_menu
from phase_3.phase3_ovs import ovs_menu
from phase_4.phase4_monitoring import monitoring_menu
from phase_5.phase5_package import package_menu

def parse_args():
    """Parse runtime flags."""
    parser = argparse.ArgumentParser(description="Linux Automation")
    parser.add_argument(
        "--log",
        action="store_true",
        help="Enable file logging"
    )
    return parser.parse_args()


def main_menu():
    """Main application menu (navigation only)."""
    return radiolist_dialog(
        title="Linux Automation",
        text="Select an option:",
        values=[
            ("network", "Network Configuration"),
            ("nft", "nftables"),
            ("ovs", "Manage OVS"),
            ("monitor", "Monitoring"),
            ("package", "Package Management"),
            ("exit", "Exit"),
        ],
    ).run()



def main():
    """Application entry point."""
    args = parse_args()

    # Initial logging setup (base)
    setup_logging(args.log, phase="main")
    logging.info("Application started")

    while True:
        choice = main_menu()

        if choice == "network":
            setup_logging(args.log, phase="phase1")
            logging.info("User entered Phase 1")
            network_menu()

        elif choice == "nft":
            setup_logging(args.log, phase="phase2")
            logging.info("User entered Phase 2")
            nftables_menu()

        elif choice == "ovs":
            setup_logging(args.log, phase="phase3")
            logging.info("User entered Phase 3")
            ovs_menu()
    
        elif choice == "monitor": 
            setup_logging(args.log, phase="phase4")
            logging.info("User entered Phase 4")   
            monitoring_menu()

        elif choice == "package":
            setup_logging(args.log, phase="phase5")
            logging.info("User entered Phase 5")
            package_menu()    
        
        elif choice == "exit" or choice is None:
            logging.info("Application exited")
            break


if __name__ == "__main__":
    main()
