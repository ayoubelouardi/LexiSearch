"""LexiSearch TUI Application."""

import sqlite3
import time
from typing import Any, Dict, Iterable, List, Optional

from textual import events, work
from textual.app import App, ComposeResult, SystemCommand
from textual.binding import Binding
from textual.containers import Horizontal, Vertical
from textual.screen import ModalScreen, Screen
from textual.widgets import Footer, Header, Input, Markdown, OptionList, Static

from src.dictionary import Dictionary


class HelpScreen(ModalScreen):
    """Screen with a dialog to show help and shortcuts."""

    CSS = """
    HelpScreen {
        align: center middle;
        background: $background 80%;
    }

    #help_dialog {
        padding: 1 2;
        width: 60%;
        height: 80%;
        border: thick $primary;
        background: $surface;
    }
    """

    BINDINGS = [
        ("escape", "dismiss", "Close"),
        ("q", "dismiss", "Close"),
        ("?", "dismiss", "Close"),
    ]

    def compose(self) -> ComposeResult:
        help_markdown = """
# LexiSearch Shortcuts

## Core Shortcuts

| Key(s) | Action |
|---|---|
| `/` | Focus Search Bar |
| `Escape` | Unfocus Search (Enter Normal Mode) |
| `Ctrl+Backspace` | Clear Search Bar |
| `Enter` | Select First Word (Search Focused) |
| `?` | Toggle Help |
| `q` | Quit Application (Normal Mode) |
| `Ctrl+c` | Quit Application (Anywhere) |

## Normal Mode Navigation (Vim Style)
*(Press `Escape` to enter Normal Mode)*

| Key | Action |
|---|---|
| `j` | Move / Scroll Down |
| `k` | Move / Scroll Up |
| `h` | Focus Word List (Left) |
| `l` | Focus Definition (Right) |
| `gg` | Jump to Top |
| `G` | Jump to Bottom |
        """
        with Vertical(id="help_dialog"):
            yield Markdown(help_markdown)


class DictionaryTUI(App):
    """A high-performance dictionary search application."""

    CSS = """
    Screen {
        background: $surface;
    }

    #search_container {
        height: auto;
        padding: 1;
        background: $boost;
    }

    #main_container {
        height: 1fr;
    }

    #word_list {
        width: 30%;
        height: 1fr;
        border-right: tall $primary;
    }
    
    #word_list:focus {
        border-right: tall $accent;
    }

    #definition_panel {
        width: 70%;
        height: 1fr;
        padding: 1 2;
        overflow-y: scroll;
    }
    
    #definition_panel:focus {
        background: $surface-lighten-1;
    }

    .word-title {
        color: $accent;
        text-style: bold;
        margin-bottom: 1;
    }

    .word-type {
        color: $secondary;
        text-style: italic;
        margin-bottom: 1;
    }

    .definition-block {
        margin-bottom: 1;
        border-bottom: solid $surface-lighten-1;
        padding-bottom: 1;
    }
    """

    BINDINGS = [
        Binding("ctrl+c", "quit", "Quit"),
        Binding("escape", "unfocus_search", "Normal Mode", show=True),
        Binding("/", "focus_search", "Search"),
        Binding(
            "ctrl+backspace", "clear_search", "Clear", key_display="Ctrl+Backspace"
        ),
        Binding("?", "show_help", "Help"),
    ]

    def __init__(self, **kwargs: Any):
        super().__init__(**kwargs)
        self.dictionary = Dictionary()
        self._search_cache: Dict[str, list] = {}
        self._last_g_press: float = 0
        self.current_word: Optional[str] = None
        self.current_results: Optional[List[tuple]] = None
        self._last_selected_text: Optional[str] = None

    def get_system_commands(self, screen: Screen) -> Iterable[SystemCommand]:
        """Override command palette to remove the Maximize and Keys options."""
        for command in super().get_system_commands(screen):
            if command.title not in ("Maximize", "Keys"):
                yield command

    def on_mount(self) -> None:
        """Initialize database connection and load word list."""
        self.load_words()
        self.query_one(Input).focus()

    def load_words(self) -> None:
        """Loads unique words from the database for fuzzy searching."""
        try:
            count = self.dictionary.word_count
            self.notify(f"Indexed {count:,} unique words", title="Success")
        except (sqlite3.Error, OSError) as e:
            self.notify(f"Error loading database: {e}", severity="error")

    def compose(self) -> ComposeResult:
        """Create child widgets for the app."""
        yield Header()
        with Vertical(id="search_container"):
            yield Input(placeholder="Type to search (fuzzy)...", id="search_input")
        with Horizontal(id="main_container"):
            yield OptionList(id="word_list")
            def_panel = Static(id="definition_panel")
            def_panel.can_focus = True
            yield def_panel
        yield Footer()

    def action_focus_search(self) -> None:
        """Focus the search input."""
        self.query_one(Input).focus()

    def action_unfocus_search(self) -> None:
        """Drop focus from search to enter normal mode."""
        self.query_one(OptionList).focus()

    def action_clear_search(self) -> None:
        """Clear the search input."""
        inp = self.query_one(Input)
        inp.value = ""
        inp.focus()

    def action_show_help(self) -> None:
        """Show the help screen."""
        if not self.query_one(Input).has_focus:
            self.push_screen(HelpScreen())

    async def on_input_changed(self, event: Input.Changed) -> None:
        """Handle live search as the user types."""
        search_term = event.value.strip().lower()
        if len(search_term) >= 1:
            self.perform_fuzzy_search(search_term)
        else:
            self.query_one(OptionList).clear_options()

    async def on_input_submitted(self, event: Input.Submitted) -> None:
        """Handle Enter key in the search bar."""
        _ = event
        option_list = self.query_one(OptionList)
        if option_list.option_count > 0:
            option_list.focus()
            option_list.highlighted = 0

    def _handle_nav_key(
        self, key: str, word_list: OptionList, def_panel: Static
    ) -> None:
        """Handle a navigation key."""
        handlers = {
            "q": self.exit,
            "h": word_list.focus,
            "l": def_panel.focus,
            "j": lambda: (
                word_list.action_cursor_down()
                if word_list.has_focus
                else def_panel.scroll_down(animate=False)
            ),
            "k": lambda: (
                word_list.action_cursor_up()
                if word_list.has_focus
                else def_panel.scroll_up(animate=False)
            ),
            "G": lambda: (self._go_to_bottom(word_list, def_panel)),
        }
        handler = handlers.get(key)
        if handler:
            handler()
        elif key == "g":
            self._handle_double_g(word_list, def_panel)

    def _go_to_bottom(self, word_list: OptionList, def_panel: Static) -> None:
        """Jump to the bottom of the focused panel."""
        if word_list.has_focus and word_list.option_count > 0:
            word_list.highlighted = word_list.option_count - 1
        elif def_panel.has_focus:
            def_panel.scroll_to(y=def_panel.max_scroll_y, animate=False)

    def _handle_double_g(self, word_list: OptionList, def_panel: Static) -> None:
        """Handle gg (double g) to jump to top."""
        current_time = time.time()
        if current_time - self._last_g_press < 0.5:
            if word_list.has_focus and word_list.option_count > 0:
                word_list.highlighted = 0
            elif def_panel.has_focus:
                def_panel.scroll_home(animate=False)
            self._last_g_press = 0
        else:
            self._last_g_press = current_time

    def on_key(self, event: events.Key) -> None:
        """Handle Vim-style navigation in Normal mode."""
        if self.query_one(Input).has_focus:
            return

        key = event.character
        if not key:
            return

        word_list = self.query_one(OptionList)
        def_panel = self.query_one("#definition_panel", Static)
        self._handle_nav_key(key, word_list, def_panel)

    def on_mouse_down(self, event: events.MouseDown) -> None:
        """Capture selection on right click before it clears."""
        if event.button == 3:
            self._last_selected_text = self.screen.get_selected_text()

    def on_mouse_up(self, event: events.MouseUp) -> None:
        """Handle right-click to copy text to clipboard."""
        if event.button == 3:
            selected_text = self._last_selected_text or self.screen.get_selected_text()

            if selected_text:
                self.copy_to_clipboard(selected_text)
                self.notify("Copied selection to clipboard")

            elif self.current_word and self.current_results:
                clean_content = f"{self.current_word.title()}\n\n"
                for i, (_w, t, d) in enumerate(self.current_results, 1):
                    clean_content += f"{i}. {t} {d}\n\n"
                self.copy_to_clipboard(clean_content.strip())
                self.notify("Copied full definition to clipboard")

            self._last_selected_text = None

    @work(exclusive=True)
    async def perform_fuzzy_search(self, search_term: str) -> None:
        """Perform a tiered hybrid search for optimal relevance and speed."""
        if search_term in self._search_cache:
            matches = self._search_cache[search_term]
        else:
            matches = self.dictionary.search(search_term, limit=40)
            self._search_cache[search_term] = matches
            if len(self._search_cache) > 200:
                self._search_cache.clear()

        if self.query_one(Input).value.strip().lower() != search_term:
            return

        self._update_word_list(matches)

    def _update_word_list(self, matches: list) -> None:
        option_list = self.query_one(OptionList)
        option_list.clear_options()
        for word in matches:
            option_list.add_option(word)

    async def on_option_list_option_highlighted(
        self, event: OptionList.OptionHighlighted
    ) -> None:
        """Fetch and display definition when a word is highlighted."""
        if event.option:
            word = str(event.option.prompt)
            self.display_definition(word)

    @work(exclusive=True)
    async def display_definition(self, word: str) -> None:
        """Fetch all definitions for a word and group them."""
        results = self.dictionary.get_definition(word)

        if results:
            self.current_word = word
            self.current_results = results
            content = f"[b underline $accent]{word.upper()}[/]\n\n"
            for i, (_w, t, d) in enumerate(results, 1):
                content += f"[b]{i}.[/] [i $secondary]{t}[/] {d}\n\n"

            self.query_one("#definition_panel", Static).update(content)
        else:
            self.current_word = None
            self.current_results = None
            self.query_one("#definition_panel", Static).update("Definition not found.")

    def on_unmount(self) -> None:
        """Close database connection on exit."""
        self.dictionary.close()


if __name__ == "__main__":
    app = DictionaryTUI()
    app.run()
