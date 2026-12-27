import argparse
from textual.app import App, ComposeResult
from textual import work
from textual.widgets import Static, Footer, Button
from sonx_music_hub.version_controller import UpdateCheckResult, check_for_update, UpdateAvailableScreen, install_update, restart_application, __version__
from sonx_music_hub.net_work_controller import check_internet_connection, OfflineScreen
from sonx_music_hub.cli_commands import check_updates_from_terminal, upgrade_from_terminal
from sonx_music_hub.log.logging import logger


class SonxMusicHub(App):
    """SONX Music Hub terminal application."""

    TITLE = "SONX MUSIC HUB"
    SUB_TITLE = "Terminal Music Player"
    ENABLE_COMMAND_PALETTE = False

    CSS = """
    Screen {
        background: #0b0b12;
        align: center middle;
    }

    #welcome {
        width: 72;
        max-width: 100%;
        height: 50;
        max-height: 100%;
        border: round #9b5cff;
        background: #151222;
        color: #ffffff;
        padding: 2 3;
        content-align: center middle;
        text-align: center;
    }

    Footer {
        background: #151222;
        color: #00e5ff;
    }
    """

    BINDINGS = [
        ("q", "quit", "Quit"),
        ("u", "check_for_updates", "Check updates")
    ]

    def __init__(self):
        super().__init__()
        self.update_result = None
        self._offline_screen = None
        self._startup_completed = False

    def compose(self) -> ComposeResult:
        yield Static(
            "[bold #a970ff]✦ SONX MUSIC HUB ✦[/bold #a970ff]\n\n"
            "[bold #00e5ff]YOUR MUSIC. YOUR TERMINAL.[/bold #00e5ff]\n\n"
            "Welcome to Sonx!\n\n"
            "A new way to experience music.\n"
            "Right from your terminal.\n\n"
            f"[#00e5ff]Version {__version__}[/#00e5ff]\n\n"
            "[bold #a970ff]● READY[/bold #a970ff]\n\n"
            "[dim]Music experience loading soon...[/dim]",
            id="welcome",
        )

        # yield Static("Checking for updates hi...", id="update-status")
        yield Footer()

    def on_mount(self) -> None:
        # First startup task: check internet connectivity.    
        self._check_network_worker()

    @work(thread=True, exclusive=True, exit_on_error=False)
    def _check_network_worker(self) -> None:
        is_connected = check_internet_connection()
    
        self.call_from_thread(
            self._handle_network_result,
            is_connected,
        )
    
    def retry_network_connection(self) -> None:
        """Called when the user presses Retry."""
        self._check_network_worker()
    
    def _handle_network_result(self, is_connected: bool) -> None:
    
        if not is_connected:
            # Show the popup only when connection is unavailable.
            if self._offline_screen is None:
                self._offline_screen = OfflineScreen()
                self.push_screen(self._offline_screen)
            else:
                # Re-enable Retry after an unsuccessful attempt.
                retry_button = self._offline_screen.query_one(
                    "#retry", Button
                )
                retry_button.disabled = False
                retry_button.label = "Retry Connection"
    
            return
    
        if self._startup_completed:
            return
    
        self._startup_completed = True
    
        # Close popup only if it exists.
        if self._offline_screen is not None:
            self._offline_screen.dismiss()
            self._offline_screen = None
    
        self.notify(
            "Internet connection established!",
            title="Connection Successful",
            severity="information",
            timeout=3,
        )
    
        self._continue_startup()
    
    def _continue_startup(self) -> None:
        """Run online-dependent startup tasks."""
    
        # First online task: check for application updates.
        self._check_for_updates(manual=False)
    
        # Add other online startup tasks here later.
        
    @work(thread=True, exclusive=True, exit_on_error=False)
    def _check_for_updates(self, manual: bool = False) -> None:
        result = check_for_update()

        # UI changes must happen on Textual's main thread.
        self.call_from_thread(
            self._finish_update_check,
            result,
            manual,
        )

    def _finish_update_check(
        self,
        result: UpdateCheckResult,
        manual: bool,
    ) -> None:
        self.update_result = result
        status = self.query_one("#update-status", Static)
        if result.update_available:
            self.push_screen(
                UpdateAvailableScreen(
                    result.current_version,
                    result.latest_version,
                )
            )
            return

        if result.error:
            status.update("")

            if manual:
                self.notify(
                    "Could not check for updates. Check your internet connection.",
                    severity="warning",
                )
            return

        if result.update_available:

            self.push_screen(
                UpdateAvailableScreen(
                    result.current_version,
                    result.latest_version,
                )
            )
            return
        else:
            self.notify(
                "No new update avilable",
                title="Update check Successful",
                severity="information",
                timeout=3,
            )

        if manual:
            self.notify("You are using the latest version.")

    def action_check_for_updates(self) -> None:
        self.notify("Checking for updates...")
        self._check_for_updates(manual=True)

    @work(thread=True, exclusive=True, exit_on_error=False)
    def install_sonx_update(self) -> None:
        """Install the update without blocking Textual."""
    
        result = install_update()
    
        self.call_from_thread(
            self._finish_installation,
            result.success,
            result.error or result.output or "Installation completed.",
        )
    
    def _finish_installation(
        self,
        success: bool,
        message: str,
    ) -> None:
        screen = self.screen
    
        if isinstance(screen, UpdateAvailableScreen):
            screen.update_finished(success, message)
    
        if success:
            self.notify(
                "Sonx Music Hub updated successfully!",
                title="Update Complete",
                severity="information",
            )
        else:
            self.notify(
                "Update installation failed.",
                title="Update Failed",
                severity="error",
            )
    
    def restart_sonx(self) -> None:
        """Restart the newly installed application."""
    
        try:
            restart_application()
            self.exit()
    
        except RuntimeError as error:
            self.notify(
                str(error),
                title="Restart Failed",
                severity="error",
            )

def main():
    parser = argparse.ArgumentParser(
        prog="sonx-music-hub",
        description="Sonx Music Hub - Terminal Music Player",
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"Sonx Music Hub {__version__}",
    )

    commands = parser.add_mutually_exclusive_group()

    commands.add_argument(
        "--check-updates",
        action="store_true",
        help="Check whether a newer version is available.",
    )

    commands.add_argument(
        "--upgrade",
        action="store_true",
        help="Check for and install an update after confirmation.",
    )

    args = parser.parse_args()

    if args.check_updates:
        check_updates_from_terminal()
        return

    if args.upgrade:
        upgrade_from_terminal()
        return

    # No CLI command supplied: launch the Textual application.
    app = SonxMusicHub()
    app.run()



if __name__ == "__main__":
    main()
