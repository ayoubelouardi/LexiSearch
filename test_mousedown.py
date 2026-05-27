from textual.app import App, ComposeResult
from textual.widgets import Static
from textual import events

class SelectionApp(App):
    def compose(self) -> ComposeResult:
        yield Static("This is some text that you can select. Highlight it and right-click.")

    def on_mouse_down(self, event: events.MouseDown) -> None:
        if event.button == 3:
            selected_text = self.screen.get_selected_text()
            self.notify(f"Selected at MouseDown: {selected_text!r}")
            # Do we need to prevent default?
            event.prevent_default()

if __name__ == "__main__":
    app = SelectionApp()
    app.run()
