
from textual.app import ComposeResult
from textual.containers import Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, Static


class OfflineScreen(ModalScreen):

    CSS = """
    OfflineScreen {
        align: center middle;
        background: rgba(0, 0, 0, 0.75);
    }

    #offline-dialog {
        width: 55;
        max-width: 90%;
        height: auto;
        padding: 2 3;
        border: round #ff5c5c;
        background: #151222;
        align: center middle;
    }

    #offline-title {
        color: #ff7070;
        text-style: bold;
        margin-bottom: 2;
    }

    #offline-message {
        color: white;
        text-align: center;
        margin-bottom: 2;
    }

    #retry {
        width: 100%;
        margin-bottom: 1;
    }

    #quit {
        width: 100%;
    }
    """

    def compose(self) -> ComposeResult:
        with Vertical(id="offline-dialog"):
            yield Static(
                "⚠ NO INTERNET CONNECTION",
                id="offline-title",
            )

            yield Static(
                "Sonx Music Hub needs an internet connection "
                "to continue startup.\n\n"
                "Please connect to the internet and try again.",
                id="offline-message",
            )

            yield Button("Retry Connection", id="retry", variant="success")
            yield Button("Quit Application", id="quit", variant="error")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "retry":
            self.query_one("#retry", Button).disabled = True
            self.query_one("#retry", Button).label = "Checking connection..."

            self.app.retry_network_connection()

        elif event.button.id == "quit":
            self.app.exit()
