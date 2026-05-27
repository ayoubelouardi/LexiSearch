"""Shared dictionary data access layer."""

import random
import sqlite3
import sys
from pathlib import Path
from typing import List, Optional, Tuple

from rapidfuzz import fuzz, process

if getattr(sys, "frozen", False):
    DB_PATH = Path(sys._MEIPASS) / "lexisearch" / "data" / "dictionary.db"  # type: ignore  # pylint: disable=protected-access
else:
    DB_PATH = Path(__file__).parent / "data" / "dictionary.db"


class Dictionary:
    """Provides read-only access to the dictionary database."""

    def __init__(self) -> None:
        self.conn = sqlite3.connect(str(DB_PATH))
        self.conn.row_factory = sqlite3.Row
        self.words: List[str] = self._load_words()

    def _load_words(self) -> List[str]:
        cursor = self.conn.cursor()
        cursor.execute("SELECT DISTINCT word FROM entries ORDER BY word")
        return [row["word"] for row in cursor.fetchall() if row["word"]]

    def get_definition(
        self, word: str, limit: Optional[int] = None
    ) -> List[Tuple[str, Optional[str], str]]:
        """Fetch definitions for a word (case-insensitive).

        Returns list of (word, wordtype, definition) tuples.
        """
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT word, wordtype, definition FROM entries WHERE word = ?",
            (word.lower(),),
        )
        results = cursor.fetchall()
        if limit is not None:
            results = results[:limit]
        return [(r["word"], r["wordtype"], r["definition"]) for r in results]

    def search(self, term: str, limit: int = 10) -> List[str]:
        """Tiered hybrid fuzzy search. Returns matching word strings."""
        if not term:
            return []

        term_lower = term.lower()
        exact: List[str] = []
        starts: List[str] = []
        contains: List[str] = []
        seen: set = set()

        for w in self.words:
            if w == term_lower:
                exact.append(w)
                seen.add(w)
            elif w.startswith(term_lower):
                starts.append(w)
                seen.add(w)
            elif term_lower in w:
                contains.append(w)
                seen.add(w)

        starts.sort(key=lambda x: (len(x), x))
        contains.sort(key=lambda x: (len(x), x))

        matches = (exact + starts + contains)[:limit]

        if len(matches) < limit:
            fuzzy_matches = process.extract(
                term_lower,
                self.words,
                scorer=fuzz.WRatio,
                limit=limit,
                score_cutoff=75,
            )
            for fw, _score, _idx in fuzzy_matches:
                if fw not in seen:
                    matches.append(fw)
                    seen.add(fw)
                    if len(matches) >= limit:
                        break

        return matches

    def random_word(self) -> Tuple[str, Optional[str], str]:
        """Return a random (word, wordtype, definition) tuple."""
        word = random.choice(self.words)
        results = self.get_definition(word, limit=1)
        if results:
            return results[0]
        return (word, None, "")

    @property
    def word_count(self) -> int:
        """Return the number of unique words in the database."""
        return len(self.words)

    def close(self) -> None:
        """Close the database connection."""
        self.conn.close()
