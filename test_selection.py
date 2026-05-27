from textual.app import App, ComposeResult
from textual.widgets import Static
from textual import events

class SelectionApp(App):
    def compose(self) -> ComposeResult:
        yield Static("This is some text that you can select. Try highlighting this and then right clicking.")

    def on_mouse_up(self, event: events.MouseUp) -> None:
        if event.button == 3:
            selected_text = self.screen.get_selected_text()
            self.notify(f"Selected: {selected_text!r}")

if __name__ == "__main__":
    app = SelectionApp()
    app.run()
