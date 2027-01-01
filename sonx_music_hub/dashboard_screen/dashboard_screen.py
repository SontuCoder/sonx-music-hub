
from textual.app import ComposeResult
from textual.containers import Vertical
from textual.screen import Screen
from textual.widgets import Button, Static, Footer
from pathlib import Path
from textual.binding import Binding
from .header import DashboardHeader

class DashboardScreen(Screen):
    """Main music dashboard."""
    AUTO_FOCUS = "" 

    BINDINGS = [
        Binding("escape", "app.pop_screen", "Back", key_display="[Esc]"),
    ]

    CSS_PATH = str(Path(__file__).parent.parent / "themes" / "dashboard.tcss")

    def compose(self) -> ComposeResult:
        yield Vertical(
            Vertical(
                DashboardHeader(),
                Static(
                    "[bold #B86BFF]✦ SONX DASHBOARD ✦[/bold #B86BFF]",
                    id="dashboard-title",
                ),
                id="dashboard-screen",
            ),
            
            Static(
                "[bold #B86BFF]SONX-MUSIC[/bold #B86BFF]\n\n"
                "[bold #FFFFFF]Terminal too small![/bold #FFFFFF]\n"
                "[dim]Minimum required size: 60x30.[/dim]\n"
                "[#39D9FF]Please enlarge your terminal window.[/#39D9FF]",
                id="dashboard-small-terminal",
            ),
        )

        yield Footer(id="dashboard-footer")

    def on_mount(self) -> None:
        self.update_responsive_layout(
            self.size.width,
            self.size.height,
        )

    def on_resize(self, event) -> None:
        self.update_responsive_layout(
            event.size.width,
            event.size.height,
        )

    def update_responsive_layout(
        self,
        width: int,
        height: int,
    ) -> None:
        too_small = width < 60 or height < 30

        self.query_one("#dashboard-screen").display = not too_small
        self.query_one("#dashboard-small-terminal").display = too_small
        self.query_one("#dashboard-footer").display = not too_small