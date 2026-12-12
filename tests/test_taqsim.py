"""Tests for the clitic segmentation and the search forms."""

import json
import os
import subprocess
import sys

import pytest

import shamy_taqsim
from shamy_taqsim import prefixes, search_forms, segment, stem, strip_article, suffixes

ENV = dict(os.environ, PYTHONIOENCODING="utf-8")


def _run(*args, **kwargs):
    """Run the CLI as UTF-8 in both directions, whatever the platform default is."""
    kwargs.pop("text", None)
    return subprocess.run(*args, env=ENV, encoding="utf-8", errors="replace", **kwargs)


# --- the pieces ------------------------------------------------------------


@pytest.mark.parametrize(
    "word, front, core, back",
    [
        ("وبيتهم", ["و"], "بيت", ["هم"]),
        ("الكتاب", ["ال"], "كتاب", []),
        ("بالمدرسة", ["ب", "ال"], "مدرسة", []),
        ("كتابهم", [], "كتاب", ["هم"]),
        ("للطلاب", ["ل", "ال"], "طلاب", []),
        ("والطلاب", ["و", "ال"], "طلاب", []),
        ("السلام", ["ال"], "سلام", []),
        ("مدرستها", [], "مدرست", ["ها"]),
        # New cases from issue #1: conjunction + article forms
        ("فالبيت", ["ف", "ال"], "بيت", []),
        ("وللطلاب", ["و", "ل", "ال"], "طلاب", []),
        ("فللمدرسة", ["ف", "ل", "ال"], "مدرسة", []),
        # Regression tests for broader gap (conjunction + preposition + article)
        ("وكالبيت", ["و", "ك", "ال"], "بيت", []),
        ("فكالبيت", ["ف", "ك", "ال"], "بيت", []),
        # بلل form (preposition + preposition + article)
        ("بللبيت", ["ب", "ل", "ال"], "بيت", []),
        # Must not change: bare word still has no prefix
        ("كتاب", [], "كتاب", []),
    ],
)
def test_a_word_is_split_into_its_clitics_and_its_stem(word, front, core, back):
    result = segment(word)
    assert result["prefixes"] == front
    assert result["stem"] == core
    assert result["suffixes"] == back


@pytest.mark.parametrize("word", ["بيت", "كتاب", "سلام", "وقت"])
def test_a_word_with_no_clitics_is_left_alone(word):
    assert segment(word) == {"prefixes": [], "stem": word, "suffixes": []}


def test_a_short_word_is_never_peeled():
    assert segment("دم")["stem"] == "دم"


def test_the_article_is_only_taken_when_a_stem_is_left():
    assert segment("ال")["stem"] == "ال"


def test_segment_rejects_a_non_string():
    with pytest.raises(TypeError):
        segment(5)


def test_the_conjunction_is_peeled_by_default():
    assert segment("وبيتهم")["prefixes"] == ["و"]


def test_a_single_letter_preposition_is_only_peeled_when_asked():
    assert segment("بالمدرسة")["prefixes"] == ["ب", "ال"]
    assert segment("كتاب")["prefixes"] == []
    assert segment("كتاب", aggressive=True)["prefixes"] == []


def test_the_inflectional_endings_are_only_peeled_when_asked():
    assert segment("مدرسة")["suffixes"] == []
    assert segment("مدرسة", aggressive=True)["suffixes"] == ["ة"]


def test_the_aggressive_profile_finds_more():
    assert stem("بالمدرسة") == "مدرسة"
    assert stem("بالمدرسة", aggressive=True) == "مدرس"


def test_the_helpers_agree_with_segment():
    assert prefixes("والطلاب") == ["و", "ال"]
    assert suffixes("كتابهم") == ["هم"]
    assert stem("كتابهم") == "كتاب"


def test_the_article_can_be_stripped_on_its_own():
    assert strip_article("الكتاب") == "كتاب"
    assert strip_article("كتاب") == "كتاب"


# --- the search forms ------------------------------------------------------


def test_a_search_form_list_includes_the_stem():
    forms = search_forms("وبيتهم")
    assert "بيت" in forms
    assert "وبيتهم" in forms


def test_the_forms_are_longest_first():
    forms = search_forms("وبيتهم")
    assert forms == sorted(forms, key=len, reverse=True)


def test_the_forms_have_no_duplicates():
    forms = search_forms("الكتاب")
    assert len(forms) == len(set(forms))


def test_a_word_with_nothing_to_peel_gives_one_form():
    assert search_forms("وقت") == ["وقت"]


def test_search_forms_rejects_a_non_string():
    with pytest.raises(TypeError):
        search_forms(None)


def test_search_forms_of_an_empty_string_is_empty():
    assert search_forms("", aggressive=False) == []
    assert search_forms("", aggressive=True) == []


# --- the package -----------------------------------------------------------


def test_the_docstring_examples_run():
    import doctest

    failures = doctest.testmod(shamy_taqsim)
    assert failures.failed == 0


def test_the_version_is_declared():
    assert shamy_taqsim.__version__ == "0.1.0"


# --- command line ----------------------------------------------------------


def test_the_cli_prints_the_pieces_as_json():
    out = _run([sys.executable, "-m", "shamy_taqsim", "وبيتهم"], capture_output=True, check=True)
    assert json.loads(out.stdout) == {"prefixes": ["و"], "stem": "بيت", "suffixes": ["هم"]}


def test_the_cli_prints_the_stem():
    out = _run([sys.executable, "-m", "shamy_taqsim", "--stem", "بالمدرسة"], capture_output=True, check=True)
    assert out.stdout.strip() == "مدرسة"


def test_the_cli_prints_the_forms():
    out = _run([sys.executable, "-m", "shamy_taqsim", "--forms", "وبيتهم"], capture_output=True, check=True)
    assert "بيت" in out.stdout.splitlines()


def test_the_cli_can_be_aggressive():
    out = _run([sys.executable, "-m", "shamy_taqsim", "--stem", "--aggressive", "بالمدرسة"], capture_output=True, check=True)
    assert out.stdout.strip() == "مدرس"


def test_the_cli_reads_standard_input():
    out = _run([sys.executable, "-m", "shamy_taqsim", "--stem"], input="كتابهم\n", capture_output=True, check=True)
    assert out.stdout.strip() == "كتاب"
