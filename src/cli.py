"""CLI output formatter for LexiSearch."""

import json
import sys
from typing import Any, Dict, List, Optional, Tuple

from src.dictionary import Dictionary


def _format_definition_plain(
    word: str,
    results: List[Tuple[str, Optional[str], str]],
    limit: Optional[int] = None,
) -> str:
    lines: List[str] = []
    for i, (_w, t, d) in enumerate(results):
        if limit is not None and i >= limit:
            break
        t_part = f" ({t})" if t else ""
        clean_def = d.replace("\n", " ").replace("   ", " ").strip()
        lines.append(f"{word}{t_part}: {clean_def}")
    return "\n".join(lines)


def _format_definition_json(
    word: str,
    results: List[Tuple[str, Optional[str], str]],
    limit: Optional[int] = None,
) -> str:
    defs: List[Dict[str, Any]] = []
    for i, (_w, t, d) in enumerate(results):
        if limit is not None and i >= limit:
            break
        defs.append({"type": t, "definition": d})
    return json.dumps({"word": word, "definitions": defs}, indent=2)


def _handle_count(d: Dictionary, args: Any) -> int:  # pylint: disable=unused-argument
    """Handle --count flag."""
    print(d.word_count)
    return 0


def _handle_random(d: Dictionary, args: Any) -> int:
    """Handle --random flag."""
    word, wtype, definition = d.random_word()
    results = [(word, wtype, definition)]
    if args.json:
        print(_format_definition_json(word, results))
    else:
        print(_format_definition_plain(word, results))
    return 0


def _handle_definition(d: Dictionary, args: Any) -> int:
    """Handle --definition flag."""
    results = d.get_definition(args.definition)
    if not results:
        print(f"Word '{args.definition}' not found.", file=sys.stderr)
        return 1
    if args.json:
        print(_format_definition_json(args.definition, results, limit=args.limit))
    else:
        print(_format_definition_plain(args.definition, results, limit=args.limit))
    return 0


def _handle_search(d: Dictionary, args: Any) -> int:
    """Handle --search flag."""
    results = d.search(args.search, limit=args.limit or 10)
    if not results:
        print(f"No matches for '{args.search}'.", file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps({"results": results}, indent=2))
    else:
        for w in results:
            print(w)
    return 0


Actions = {
    "count": _handle_count,
    "random": _handle_random,
    "definition": _handle_definition,
    "search": _handle_search,
}


def run_cli(args: Any) -> Optional[int]:
    """Run CLI mode. Returns exit code or None if no CLI action requested."""
    for action_name, handler in Actions.items():
        if getattr(args, action_name, None):
            d = Dictionary()
            try:
                return handler(d, args)
            finally:
                d.close()
    return None
