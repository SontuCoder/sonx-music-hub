from pathlib import Path
from textual.app import ComposeResult
from textual.containers import Horizontal
from textual.widgets import Button, Input, Static
from sonx_music_hub.themes.icons import ICONS


class DashboardHeader(Horizontal):
    """Top navigation header for Sonx Music Hub."""
    CSS_PATH = str(Path(__file__).parent.parent / "themes" / "dashboard.tcss")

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