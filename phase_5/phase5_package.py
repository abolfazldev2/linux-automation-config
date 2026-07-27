import logging
from prompt_toolkit.shortcuts import radiolist_dialog, message_dialog
from phase_5.install import install_package
from phase_5.remove import remove_package
from phase_5.search import search_package
from phase_5.info import package_info
from phase_5.installed import installed_packages
from phase_5.update import update_repository
from phase_5.upgrade import upgrade_packages
from phase_5.clean import clean_package_cache



def package_menu():
    while True:
        choice = radiolist_dialog(
            title="Package Management",
            text="Select an option:",
            values=[
                ("install", "Install Package"),
                ("remove", "Remove Package"),
                ("search", "Search Package"),
                ("info", "Package Information"),
                ("installed", "Installed Packages"),
                ("update", "Update Repository"),
                ("upgrade", "Upgrade Packages"),
                ("clean", "Clean Package Cache"),
                ("back", "Back"),
            ],
        ).run()

        if choice == "install":
            install_package()

        elif choice == "remove":
            remove_package()

        elif choice == "search":
            search_package()

        elif choice == "info":
            package_info()

        elif choice == "installed":
            installed_packages()

        elif choice == "update":
            update_repository()

        elif choice == "upgrade":
            upgrade_packages()
            
        elif choice == "clean":
            clean_package_cache()

        elif choice == "back" or choice is None:
            logging.info("Leaving Package Management")
            break
