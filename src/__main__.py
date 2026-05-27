"""Entry point for LexiSearch - TUI or CLI."""

import argparse
import sys
from importlib.metadata import version


def _positive_int(value: str) -> int:
    """Argument type that ensures a positive integer."""
    try:
        ivalue = int(value)
    except ValueError as e:
        raise argparse.ArgumentTypeError(f"invalid integer: {value}") from e
    if ivalue <= 0:
        raise argparse.ArgumentTypeError(f"must be positive: {value}")
    return ivalue


def get_version() -> str:
    """Return the package version."""
    try:
        return version("lexisearch")
    except (ImportError, TypeError):
        return "0.2.0-beta"


def create_parser() -> argparse.ArgumentParser:
    """Create the argument parser."""
    parser = argparse.ArgumentParser(
        prog="lexisearch",
        description="A blazing fast, fuzzy-search enabled English dictionary.",
        epilog="Run without arguments to launch the TUI.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {get_version()}",
    )
    parser.add_argument(
        "-d",
        "--definition",
        metavar="WORD",
        help="Look up a word definition",
    )
    parser.add_argument(
        "-s",
        "--search",
        metavar="TERM",
        help="Fuzzy-search for words",
    )
    parser.add_argument(
        "-n",
        "--limit",
        type=_positive_int,
        metavar="N",
        help="Max results for --search or max definitions for --definition",
    )
    parser.add_argument(
        "-c",
        "--count",
        action="store_true",
        help="Show total unique word count",
    )
    parser.add_argument(
        "-r",
        "--random",
        action="store_true",
        help="Show a random word and its definition",
    )
    parser.add_argument(
        "-j",
        "--json",
        action="store_true",
        help="Output results as JSON",
    )
    return parser


def main():
    """Parse args and dispatch to CLI or TUI."""
    parser = create_parser()
    args = parser.parse_args()

    from src.cli import run_cli  # pylint: disable=import-outside-toplevel

    result = run_cli(args)
    if result is None:
        from src.app import \
            DictionaryTUI  # pylint: disable=import-outside-toplevel

        app = DictionaryTUI()
        app.run()
    else:
        sys.exit(result)


if __name__ == "__main__":
    main()
