from prompt_toolkit.shortcuts import (
    input_dialog,
    message_dialog,
    yes_no_dialog,
)


def text_input(title: str, text: str):
    """
    Show a text input dialog.

    Returns:
        str | None
    """
    return input_dialog(
        title=title,
        text=text,
    ).run()


def confirm(title: str, text: str):
    """
    Show confirmation dialog.

    Returns:
        bool
    """
    return yes_no_dialog(
        title=title,
        text=text,
    ).run()


def show_error(text: str):
    """Show error dialog."""

    message_dialog(
        title="Error",
        text=text,
    ).run()


def show_success(text: str):
    """Show success dialog."""

    message_dialog(
        title="Success",
        text=text,
    ).run()


def show_info(title: str, text: str):
    """Show information dialog."""

    message_dialog(
        title=title,
        text=text,
    ).run()