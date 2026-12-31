
from textual.app import ComposeResult
from textual.containers import Vertical
from textual.screen import Screen
from textual.widgets import Button, Static, Footer
from pathlib import Path
from textual.binding import Binding
from .header import DashboardHeader

class DashboardScreen(Screen):
    """Main music dashboard."""

    BINDINGS = [
    Binding("esc", "app.pop_screen", "Back", key_display="[Esc]"),
]
    CSS_PATH = str(Path(__file__).parent.parent / "theme" / "dashboard.tcss")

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
    "Checking bindings...",
    id="binding-debug",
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

    # def on_mount(self) -> None:
    #     self.update_responsive_layout(
    #         self.size.width,
    #         self.size.height,
    #     )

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

    def action_go_back(self) -> None:
        self.app.pop_screen()
    
    def action_quit_app(self) -> None:
        self.app.exit()
    
    def action_check_updates(self) -> None:
        self.app.action_check_for_updates()
    
    def action_open_help(self) -> None:
        self.app.action_show_help()

    def on_mount(self) -> None:
        self.update_responsive_layout(
            self.size.width,
            self.size.height,
        )
    
        self.call_after_refresh(self.debug_bindings)
    
    def debug_bindings(self) -> None:
        lines = ["[bold #39D9FF]ACTIVE BINDINGS[/bold #39D9FF]"]
    
        for key, active in self.active_bindings.items():
            binding = active.binding
    
            lines.append(
                f"{key} -> {binding.action} | "
                f"{binding.description} | "
                f"Enabled: {active.enabled}"
            )
    
        self.query_one("#binding-debug", Static).update(
            "\n".join(lines)
        )