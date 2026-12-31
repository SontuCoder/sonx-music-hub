from pathlib import Path
from textual.app import ComposeResult
from textual.containers import Horizontal
from textual.widgets import Button, Input, Static
from sonx_music_hub.theme.icons import ICONS


class DashboardHeader(Horizontal):
    """Top navigation header for Sonx Music Hub."""
    CSS_PATH = str(Path(__file__).parent.parent / "theme" / "dashboard.tcss")

    def compose(self) -> ComposeResult:

        # Sonx brand
        yield Static(
            "[bold]✦ SONX[/bold]",
            id="sonx-logo",
        )
        # Search section
        with Horizontal(id="header-search-box"):
            yield Static(ICONS["search"], id="search-icon")

            yield Input(
                placeholder="What do you want to play?",
                id="header-search-input",
            )

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id != "header-home":
            return
    
        app = self.app
    
        # Find Dashboard in the current screen stack.
        dashboard = next(
            (
                screen
                for screen in app.screen_stack
                if screen.__class__.__name__ == "DashboardScreen"
            ),
            None,
        )
    
        # Dashboard doesn't exist in the stack.
        if dashboard is None:
            return
    
        # Already on Dashboard: do nothing.
        if app.screen is dashboard:
            pass
            return
    
        # Close screens until Dashboard becomes active.
        while app.screen is not dashboard:
            app.pop_screen()
