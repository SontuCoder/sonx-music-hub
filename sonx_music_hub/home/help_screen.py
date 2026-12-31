from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, Static
from pathlib import Path


class HelpScreen(ModalScreen):
    """Popup displaying application shortcuts and help."""

    BINDINGS = [
        ("h", "close_help", "Close help"),
        ("escape", "close_help", "Close help"),
    ]

    CSS_PATH = str(Path(__file__).parent.parent / "theme" / "home.tcss")

    def compose(self) -> ComposeResult:
        yield Vertical(
            Horizontal(
                Static("✦ SONX HELP ✦", id="help-title"),
                Button("Back", id="back", variant="primary"),
                id="help-header",
            ),
            Static(
                "[bold #39D9FF]KEYS   SHORTCUTS[/bold #39D9FF]\n\n"
                "[bold]q[/bold]       Quit Sonx Music Hub\n"
                "[bold]u[/bold]       Check for updates\n"
                "[bold]h[/bold]       Open / Close this help popup\n"
                "[bold]Esc[/bold]     Close this help popup\n\n"
                "[bold #39D9FF]HELP NOTE[/bold #39D9FF]\n"
                "Use the shortcuts shown in the footer to navigate",
                id="help-content",
            ),
            id="help-dialog",
        )

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "back":
            self.dismiss()

    def action_close_help(self) -> None:
        self.dismiss()