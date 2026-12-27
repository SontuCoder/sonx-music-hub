
from textual.app import ComposeResult
from textual.containers import Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, Static, ProgressBar

class UpdateAvailableScreen(ModalScreen):
    """Update dialog with installation progress and restart."""

    CSS = """
    UpdateAvailableScreen {
        align: center middle;
        background: rgba(0, 0, 0, 0.75);
    }

    #update-dialog {
        width: 65;
        max-width: 90%;
        height: auto;
        border: round #9b5cff;
        background: #151222;
        padding: 2 3;
        align: center middle;
    }

    #update-title {
        color: #a970ff;
        text-style: bold;
        margin-bottom: 1;
    }

    #update-details {
        color: white;
        text-align: center;
        margin-bottom: 1;
    }

    #install-log {
        height: 6;
        overflow-y: auto;
        color: #00e5ff;
        margin: 1 0;
    }

    #update-progress {
        margin: 1 0;
    }

    Button {
        width: 100%;
        margin-top: 1;
    }
    """

    BINDINGS = [
        ("escape", "close", "Close"),
    ]

    def __init__(self, current_version: str, latest_version: str):
        super().__init__()
        self.current_version = current_version
        self.latest_version = latest_version
        self.installing = False
        self.installed = False

    def compose(self) -> ComposeResult:
        with Vertical(id="update-dialog"):
            yield Static(
                "✦ SONX UPDATE AVAILABLE ✦",
                id="update-title",
            )

            yield Static(
                f"Installed version: {self.current_version}\n"
                f"Latest version: {self.latest_version}",
                id="update-details",
            )

            yield ProgressBar(
                total=None,
                id="update-progress",
            )

            yield Static("", id="install-log")

            yield Button(
                "Update Now",
                variant="success",
                id="update",
            )

            yield Button(
                "Restart Sonx Music Hub",
                variant="success",
                id="restart",
                disabled=True,
            )

            yield Button(
                "Close",
                variant="primary",
                id="close",
            )

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "update" and not self.installing:
            self.installing = True

            event.button.disabled = True
            event.button.label = "Installing..."

            self.query_one("#update-title", Static).update(
                "INSTALLING SONX UPDATE"
            )

            self.query_one("#update-details", Static).update(
                "Please wait. Do not close the application."
            )

            self.app.install_sonx_update()

        elif event.button.id == "restart" and self.installed:
            self.app.restart_sonx()

        elif event.button.id == "close" and not self.installing:
            self.dismiss()

    def set_install_message(self, message: str) -> None:
        self.query_one("#install-log", Static).update(message)

    def update_finished(self, success: bool, message: str) -> None:
        self.installing = False

        self.query_one("#update-progress", ProgressBar).update(
            total=1,
            progress=1,
        )

        self.set_install_message(message)

        if success:
            self.installed = True

            self.query_one("#update-title", Static).update(
                "UPDATE INSTALLED SUCCESSFULLY"
            )

            self.query_one("#update-details", Static).update(
                "Sonx Music Hub has been updated."
            )

            self.query_one("#restart", Button).disabled = False

        else:
            self.query_one("#update-title", Static).update(
                "UPDATE FAILED"
            )

            self.query_one("#update-details", Static).update(
                "The update could not be installed. "
                "Please check the error and try again."
            )

            update_button = self.query_one("#update", Button)
            update_button.disabled = False
            update_button.label = "Retry Update"

    def action_close(self) -> None:
        if not self.installing:
            self.dismiss()