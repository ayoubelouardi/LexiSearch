"""Tests for the Dictionary data access layer."""

from pathlib import Path

import pytest

from src.dictionary import DB_PATH, Dictionary


@pytest.fixture
def dict_instance():
    d = Dictionary()
    yield d
    d.close()


def test_db_path_exists():
    assert Path(DB_PATH).exists(), "Database file not found"


def test_word_count(dict_instance):
    count = dict_instance.word_count
    assert count > 100000, f"Expected >100k words, got {count}"


def test_get_definition_found(dict_instance):
    results = dict_instance.get_definition("hello")
    assert len(results) >= 1
    word, wtype, definition = results[0]
    assert word == "hello"
    assert isinstance(definition, str)
    assert len(definition) > 0


def test_get_definition_not_found(dict_instance):
    results = dict_instance.get_definition("xyznonexistent123")
    assert results == []


def test_get_definition_limit(dict_instance):
    results = dict_instance.get_definition("a", limit=2)
    assert len(results) <= 2


def test_get_definition_case_insensitive(dict_instance):
    results_lower = dict_instance.get_definition("hello")
    results_upper = dict_instance.get_definition("HELLO")
    results_title = dict_instance.get_definition("Hello")
    assert results_lower == results_upper
    assert results_lower == results_title


def test_search_returns_results(dict_instance):
    results = dict_instance.search("hello")
    assert len(results) >= 1
    assert "hello" in results


def test_search_empty_term(dict_instance):
    results = dict_instance.search("")
    assert results == []


def test_search_limit(dict_instance):
    results = dict_instance.search("a", limit=5)
    assert len(results) <= 5
    results_default = dict_instance.search("a")
    assert len(results_default) <= 10  # default limit


def test_search_fuzzy_fallback(dict_instance):
    results = dict_instance.search("dictionry")  # typo
    assert len(results) >= 1
    assert "dictionary" in results


def test_search_no_match(dict_instance):
    results = dict_instance.search("zzzzzzzzzz")
    assert results == []


def test_random_word(dict_instance):
    word, wtype, definition = dict_instance.random_word()
    assert isinstance(word, str)
    assert len(word) > 0
    assert isinstance(definition, str)
    assert len(definition) > 0


def test_random_word_different_calls(dict_instance):
    results = {dict_instance.random_word()[0] for _ in range(5)}
    assert len(results) > 1  # at least 2 different words in 5 tries
