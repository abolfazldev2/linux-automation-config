from prompt_toolkit.widgets import TextArea, Dialog
from prompt_toolkit.layout import Layout
from prompt_toolkit.application import Application
from prompt_toolkit.key_binding import KeyBindings


def show_scrollable_text(title: str, text: str):
    """Show large text content inside a scrollable TUI window."""
    text_area = TextArea(
        text=text,
        read_only=True,
        scrollbar=True,
        line_numbers=False
    )

    kb = KeyBindings()

    @kb.add("q")
    @kb.add("escape")
    def _(event):
        event.app.exit()

    dialog = Dialog(
        title=title,
        body=text_area,
        buttons=[],
    )

    app = Application(
        layout=Layout(dialog),
        key_bindings=kb,
        full_screen=True,
    )

    app.run()
