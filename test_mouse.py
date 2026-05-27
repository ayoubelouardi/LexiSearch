from textual.app import App
from textual import events

class MouseApp(App):
    def on_mouse_up(self, event: events.MouseUp):
        self.notify(f"Mouse up button: {event.button}")

if __name__ == "__main__":
    app = MouseApp()
    app.run(headless=True)
