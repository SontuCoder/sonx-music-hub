
from textual.app import App, ComposeResult
from textual.widgets import Static, Footer


class SonxMusicHub(App):
    """SONX Music Hub terminal application."""

    TITLE = "SONX MUSIC HUB"
    SUB_TITLE = "Terminal Music Player"

    CSS = """
    Screen {
        background: #0b0b12;
        align: center middle;
    }

    #welcome {
        width: 72;
        max-width: 90%;
        height: 18;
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
    ]

    def compose(self) -> ComposeResult:
        yield Static(
            "[bold #a970ff]✦ SONX MUSIC HUB ✦[/bold #a970ff]\n\n"
            "[bold #00e5ff]YOUR MUSIC. YOUR TERMINAL.[/bold #00e5ff]\n\n"
            "Welcome to Sonx!\n\n"
            "A new way to experience music.\n"
            "Right from your terminal.\n\n"
            "[#00e5ff]Version 0.1.0[/#00e5ff]\n\n"
            "[bold #a970ff]● READY[/bold #a970ff]\n\n"
            "[dim]Music experience loading soon...[/dim]",
            id="welcome",
        )

        yield Footer()


def main():
    app = SonxMusicHub()
    app.run()


if __name__ == "__main__":
    main()
