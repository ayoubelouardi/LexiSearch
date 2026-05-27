"""Tests for the __main__ argument parser."""

import sys
from io import StringIO

import pytest

from src.__main__ import create_parser


class TestArgParser:
    def test_parser_created(self):
        parser = create_parser()
        assert parser is not None
        assert parser.prog == "lexisearch"

    def test_version(self):
        parser = create_parser()
        with pytest.raises(SystemExit) as exc:
            parser.parse_args(["--version"])
        assert exc.value.code == 0

    def test_default_no_args(self):
        parser = create_parser()
        args = parser.parse_args([])
        assert args.definition is None
        assert args.search is None
        assert args.count is False
        assert args.random is False
        assert args.json is False
        assert args.limit is None

    def test_definition_arg(self):
        parser = create_parser()
        args = parser.parse_args(["-d", "hello"])
        assert args.definition == "hello"

        args = parser.parse_args(["--definition", "world"])
        assert args.definition == "world"

    def test_search_arg(self):
        parser = create_parser()
        args = parser.parse_args(["-s", "hello"])
        assert args.search == "hello"

        args = parser.parse_args(["--search", "world"])
        assert args.search == "world"

    def test_count_flag(self):
        parser = create_parser()
        args = parser.parse_args(["-c"])
        assert args.count is True

        args = parser.parse_args(["--count"])
        assert args.count is True

    def test_random_flag(self):
        parser = create_parser()
        args = parser.parse_args(["-r"])
        assert args.random is True

        args = parser.parse_args(["--random"])
        assert args.random is True

    def test_json_flag(self):
        parser = create_parser()
        args = parser.parse_args(["-j"])
        assert args.json is True

        args = parser.parse_args(["--json"])
        assert args.json is True

    def test_limit_arg(self):
        parser = create_parser()
        args = parser.parse_args(["-n", "5"])
        assert args.limit == 5

        args = parser.parse_args(["--limit", "20"])
        assert args.limit == 20

    def test_combined_args(self):
        parser = create_parser()
        args = parser.parse_args(["-d", "hello", "-n", "3", "-j"])
        assert args.definition == "hello"
        assert args.limit == 3
        assert args.json is True

        args = parser.parse_args(["-s", "test", "-n", "15"])
        assert args.search == "test"
        assert args.limit == 15

    def test_invalid_limit(self):
        parser = create_parser()
        with pytest.raises(SystemExit):
            parser.parse_args(["-n", "0"])
