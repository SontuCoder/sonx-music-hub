import argparse
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual import work
from pathlib import Path
from textual.containers import Vertical, Center
from textual.widgets import Static, Footer, Button
from sonx_music_hub.version_controller import UpdateCheckResult, check_for_update, UpdateAvailableScreen, install_update, restart_application, __version__
from sonx_music_hub.net_work_controller import check_internet_connection, OfflineScreen
from sonx_music_hub.cli_commands import check_updates_from_terminal, upgrade_from_terminal
from sonx_music_hub.log.logging import logger
from sonx_music_hub.home import get_responsive_logo, HelpScreen
from sonx_music_hub.dashboard_screen import DashboardScreen


class SonxMusicHub(App):
    """SONX Music Hub terminal application."""

    TITLE = "SONX MUSIC HUB"
    SUB_TITLE = "Terminal Music Player"
    ENABLE_COMMAND_PALETTE = False

    CSS_PATH = str(Path(__file__).parent / "themes" / "home.tcss")

    BINDINGS = [
        Binding("q", "quit", "Quit", key_display="[Q]"),
        Binding("u", "check_for_updates", "Check updates", key_display="[U]"),
        Binding("h", "show_help", "Help", key_display="[H]"),
    ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.update_result = None
        self._offline_screen = None
        self._startup_completed = False

    def compose(self) -> ComposeResult:
        yield Vertical(
            Vertical(
                Static(
                    f"[bold]{get_responsive_logo(self.size.width)}[/bold]\n",
                    id="logo",
                ),
                Static(
                    f"[dim]v{__version__}[/dim]",
                    id="version",
                ),
                id="brand-header"
            ),
            Vertical(
                Static(
                    "[bold #39D9FF]YOUR MUSIC. YOUR TERMINAL.[/bold #39D9FF]",
                    id="tagline",
                ),
                Static(
                    "[italic #FFFFFF]Welcome to Sonx![/italic #FFFFFF]",
                    id="welcome",
                ),
                Static(
                    "[dim]A new way to experience music.[/dim]",
                    id="description",
                ),
                Center(
                    Button(
                        "Go to Dashboard",
                        id="open-dashboard",
                        variant="primary",
                    ),
                    id="dashboard-button-container",
                ),
                id="home-content"
            ),
            Static("", id="update-status"),
            id="home-screen",
        )
        
        yield Static(
            "[bold #B86BFF]SONX-MUSIC[/bold #B86BFF]\n\n"
            "[bold #FFFFFF]Terminal too small![/bold #FFFFFF]\n"
            "[dim]Minimum required size: 60x30.[/dim]\n"
            "[#39D9FF]Please enlarge your terminal window.[/#39D9FF]",
            id="small-terminal",
        )
        yield Footer(id="app-footer")

    def on_mount(self) -> None:
        self._update_responsive_layout(
            self.size.width,
            self.size.height,
        )
    
        # Check immediately when Sonx starts.
        self._check_network_worker()
    
        # Check the connection every 5 seconds.
        self.set_interval(
            5,
            self._check_network_worker,
            name="network-monitor",
        )
    
    def on_resize(self, event) -> None:
        self._update_responsive_layout(event.size.width, event.size.height)
    
    def _update_responsive_layout(self, width: int, height: int) -> None:
        too_small = width < 60 or height < 30
    
        self.query_one("#home-screen").display = not too_small
        self.query_one("#small-terminal").display = too_small
        self.query_one("#app-footer").display = not too_small
    
        if not too_small:
            self.query_one("#logo", Static).update(
                f"[bold]{get_responsive_logo(width)}[/bold]"
            )
            
    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "open-dashboard":
            self.push_screen(DashboardScreen())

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
    
            if self._offline_screen is None:
                self._offline_screen = OfflineScreen()
                self.push_screen(self._offline_screen)
    
            else:
                retry_button = self._offline_screen.query_one(
                    "#retry", Button
                )
                retry_button.disabled = False
                retry_button.label = "Retry Connection"
    
            return
    
        # Internet is available.
        # Close the offline popup if it exists.
        if self._offline_screen is not None:
            self._offline_screen.dismiss()
            self._offline_screen = None
    
        # Don't repeat startup tasks after the first successful connection.
        if self._startup_completed:
            return
    
        self._startup_completed = True
    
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
                    timeout=3
                )
            return

        self.notify(
            "No new update avilable",
            title="Update check Successful",
            severity="information",
            timeout=3,
        )

        if manual:
            self.notify("You are using the latest version.", timeout=3)

    def action_check_for_updates(self) -> None:
        self.notify("Checking for updates...", timeout=3)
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

    def action_show_help(self) -> None:
        """Open the keyboard shortcuts popup."""
        if isinstance(self.screen, HelpScreen):
            return
        self.push_screen(HelpScreen())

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
