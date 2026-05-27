"""Tests for the CLI module."""

import json
import sys
from io import StringIO
from types import SimpleNamespace

import pytest

from src.cli import run_cli


def _call_cli(**kwargs):
    """Helper to call run_cli with keyword args as namespace attributes."""
    args = SimpleNamespace(**kwargs)
    out = StringIO()
    err = StringIO()
    old_out = sys.stdout
    old_err = sys.stderr
    sys.stdout = out
    sys.stderr = err
    try:
        exit_code = run_cli(args)
    finally:
        sys.stdout = old_out
        sys.stderr = old_err
    return exit_code, out.getvalue(), err.getvalue()


class TestCliCount:
    def test_count(self):
        exit_code, out, err = _call_cli(count=True, definition=None, search=None,
                                         limit=None, random=False, json=False)
        assert exit_code == 0
        count = int(out.strip())
        assert count > 100000


class TestCliRandom:
    def test_random_plain(self):
        exit_code, out, err = _call_cli(count=False, definition=None, search=None,
                                        limit=None, random=True, json=False)
        assert exit_code == 0
        assert ":" in out
        assert "\n" in out

    def test_random_json(self):
        exit_code, out, err = _call_cli(count=False, definition=None, search=None,
                                        limit=None, random=True, json=True)
        assert exit_code == 0
        data = json.loads(out)
        assert "word" in data
        assert "definitions" in data


class TestCliDefinition:
    def test_definition_found_plain(self):
        exit_code, out, err = _call_cli(count=False, definition="hello", search=None,
                                        limit=None, random=False, json=False)
        assert exit_code == 0
        assert "hello" in out.lower()
        assert ":" in out  # wordtype prefix

    def test_definition_found_with_limit(self):
        exit_code, out, err = _call_cli(count=False, definition="a", search=None,
                                        limit=2, random=False, json=False)
        assert exit_code == 0
        lines = [l for l in out.split("\n") if l.strip()]
        assert len(lines) <= 2

    def test_definition_not_found(self):
        exit_code, out, err = _call_cli(count=False, definition="xyznonexistent123",
                                        search=None, limit=None, random=False, json=False)
        assert exit_code == 1
        assert err.strip() != ""

    def test_definition_json(self):
        exit_code, out, err = _call_cli(count=False, definition="hello", search=None,
                                        limit=1, random=False, json=True)
        assert exit_code == 0
        data = json.loads(out)
        assert data["word"] == "hello"
        assert len(data["definitions"]) == 1


class TestCliSearch:
    def test_search_found_plain(self):
        exit_code, out, err = _call_cli(count=False, definition=None, search="hello",
                                        limit=None, random=False, json=False)
        assert exit_code == 0
        assert "hello" in out

    def test_search_with_limit(self):
        exit_code, out, err = _call_cli(count=False, definition=None, search="a",
                                        limit=3, random=False, json=False)
        assert exit_code == 0
        lines = [l for l in out.split("\n") if l.strip()]
        assert len(lines) <= 3

    def test_search_default_limit(self):
        exit_code, out, err = _call_cli(count=False, definition=None, search="a",
                                        limit=None, random=False, json=False)
        lines = [l for l in out.split("\n") if l.strip()]
        assert len(lines) <= 10  # default limit

    def test_search_no_match(self):
        exit_code, out, err = _call_cli(count=False, definition=None,
                                        search="zzzzzzzzzz", limit=None,
                                        random=False, json=False)
        assert exit_code == 1
        assert err.strip() != ""

    def test_search_json(self):
        exit_code, out, err = _call_cli(count=False, definition=None, search="hello",
                                        limit=2, random=False, json=True)
        assert exit_code == 0
        data = json.loads(out)
        assert "results" in data
        assert isinstance(data["results"], list)
        assert len(data["results"]) <= 2


class TestCliNoArgs:
    def test_no_action_returns_none(self):
        """No args should return None (signal to launch TUI)."""
        args = SimpleNamespace(count=False, definition=None, search=None,
                               limit=None, random=False, json=False)
        result = run_cli(args)
        assert result is None
