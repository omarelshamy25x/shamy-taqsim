"""shamy-taqsim: peel the clitics off an Arabic word so search can match the stem.

Arabic attaches its article, its conjunction and its prepositions to the front of a word, and its
pronouns to the back. ``وبيتهم`` is *and* + *house* + *their*, and a search index that treats it as
one string never matches ``بيت``.

This is a segmenter, not a morphological analyser: it knows the closed sets of clitics, applies
them longest-first with a length floor, and offers a stem for matching. It has no lexicon, so the
default profile is the conservative one.

    >>> from shamy_taqsim import segment, stem, search_forms
    >>> segment("\u0648\u0628\u064a\u062a\u0647\u0645")["stem"]
    'بيت'
    >>> stem("\u0628\u0627\u0644\u0645\u062f\u0631\u0633\u0629")
    'مدرسة'
"""

from __future__ import annotations

from ._segments import (
    ARTICLE_PREFIXES,
    CONJUNCTION_PREFIXES,
    INFLECTION_SUFFIXES,
    LETTER_PREFIXES,
    PRONOUN_SUFFIXES,
    segment,
    search_forms,
    stem,
    strip_article,
    suffixes,
    prefixes,
)

__version__ = "0.1.0"

__all__ = [
    "segment",
    "stem",
    "search_forms",
    "strip_article",
    "prefixes",
    "suffixes",
    "ARTICLE_PREFIXES",
    "CONJUNCTION_PREFIXES",
    "LETTER_PREFIXES",
    "PRONOUN_SUFFIXES",
    "INFLECTION_SUFFIXES",
]
