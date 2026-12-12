"""Peeling the prefixes and the suffixes off an Arabic word.

Arabic attaches its prepositions, its conjunction and its article to the front of a word, and its
pronouns to the back. ``وبيتهم`` is three pieces: *and* + *house* + *their*. A search index that
treats it as one string never matches ``بيت``.

This is a segmenter, not a morphological analyser. It knows the closed sets of clitics, it applies
them longest-first, and it refuses to peel a word down to nothing. It has no lexicon, so a word
whose first letter happens to look like a preposition can be peeled wrongly; that is why the
default profile is the conservative one, why every rule has a length floor, and why the result is
offered as a stem for matching rather than as a grammatical analysis.
"""

from __future__ import annotations

#: The prefixes that end in the article, longest first. These are safe: nothing else in Arabic
#: starts a word with ``بال`` and means something different.
ARTICLE_PREFIXES = (
    ("وبال", ("و", "ب", "ال")),
    ("فبال", ("ف", "ب", "ال")),
    ("كال", ("ك", "ال")),
    ("وال", ("و", "ال")),
    ("بال", ("ب", "ال")),
    ("بلل", ("ب", "ل", "ال")),
    ("لل", ("ل", "ال")),
    ("ال", ("ال",)),
)

#: The conjunction: one letter, and it adds a word rather than changing it, so it is peeled by
#: default as long as plenty of word is left behind it.
CONJUNCTION_PREFIXES = (
    ("و", ("و",)),
    ("ف", ("ف",)),
)

#: The single-letter prepositions. They are real, and they are also the first letter of a great many
#: words, so they are only taken in the aggressive profile, and only with a long word behind them.
LETTER_PREFIXES = (
    ("ب", ("ب",)),
    ("ك", ("ك",)),
    ("ل", ("ل",)),
)

#: Pronoun suffixes: these close a word and nothing else, so they are the safe half of the suffix
#: set.
PRONOUN_SUFFIXES = (
    ("هما", ("هما",)),
    ("كما", ("كما",)),
    ("هم", ("هم",)),
    ("هن", ("هن",)),
    ("كم", ("كم",)),
    ("كن", ("كن",)),
    ("نا", ("نا",)),
    ("ها", ("ها",)),
    ("ه", ("ه",)),
    ("ك", ("ك",)),
    ("ي", ("ي",)),
)

#: The inflectional endings: plural, feminine, and the sound masculine plural. They are left on by
#: default, because removing them changes the word rather than revealing it.
INFLECTION_SUFFIXES = (
    ("ات", ("ات",)),
    ("ون", ("ون",)),
    ("ين", ("ين",)),
    ("وا", ("وا",)),
    ("ة", ("ة",)),
)

#: A stem shorter than this is not a stem, so the peel that produced it is undone.
MIN_STEM = 3

#: A single-letter prefix needs this much word behind it, which is what keeps ``كتاب`` from losing
#: its ``ك``.
MIN_AFTER_LETTER = 4

#: A word shorter than this is left alone; there is nothing to peel.
MIN_WORD = 3


def _match_prefix(word: str, aggressive: bool):
    """The matched prefix as ``(pieces, written)``, or ``None``.

    ``written`` is what actually appeared, which is not always the pieces joined: ``لل`` is ``ل``
    plus the article, written with the article's alef absorbed. Slicing by the pieces would take
    one letter too many off the stem.

    We first try the article prefixes (which include conjunction+article forms like ``وال``).
    If that fails, we try a bare conjunction; if one matches we then check whether the
    remainder starts with an article prefix, which handles cases like ``فال`` (``ف`` + ``ال``),
    ``ولل`` (``و`` + ``ل`` + ``ال``), ``وكال`` (``و`` + ``ك`` + ``ال``), etc.
    """
    # Direct article prefix match (including conjunction+article forms already in the table)
    for written, pieces in ARTICLE_PREFIXES:
        if word.startswith(written) and len(word) - len(written) >= MIN_STEM:
            return list(pieces), written

    # Try bare conjunction, then see if the rest has an article prefix
    for written, pieces in CONJUNCTION_PREFIXES:
        if word.startswith(written) and len(word) - len(written) >= MIN_AFTER_LETTER:
            rest = word[len(written):]
            for art_written, art_pieces in ARTICLE_PREFIXES:
                if rest.startswith(art_written) and len(rest) - len(art_written) >= MIN_STEM:
                    return list(pieces) + list(art_pieces), written + art_written
            # No article after the conjunction
            return list(pieces), written

    if aggressive:
        for written, pieces in LETTER_PREFIXES:
            if word.startswith(written) and len(word) - len(written) >= MIN_AFTER_LETTER:
                rest = word[len(written):]
                # After a letter prefix, check for article prefix (e.g., "ب" + "ال" -> "بال")
                for art_written, art_pieces in ARTICLE_PREFIXES:
                    if rest.startswith(art_written) and len(rest) - len(art_written) >= MIN_STEM:
                        return list(pieces) + list(art_pieces), written + art_written
                # No article after the letter prefix
                return list(pieces), written
    return None


def prefixes(word: str, aggressive: bool = False) -> list:
    """The prefixes of ``word``, as the pieces they are made of, without the stem."""
    matched = _match_prefix(word, aggressive)
    return matched[0] if matched else []


def suffixes(word: str, aggressive: bool = False) -> list:
    """The suffixes of ``word``, as the pieces they are made of, without the stem."""
    for written, pieces in PRONOUN_SUFFIXES:
        if word.endswith(written) and len(word) - len(written) >= MIN_STEM:
            return list(pieces)
    if aggressive:
        for written, pieces in INFLECTION_SUFFIXES:
            if word.endswith(written) and len(word) - len(written) >= MIN_STEM:
                return list(pieces)
    return []


def segment(word: str, aggressive: bool = False) -> dict:
    """Split ``word`` into ``prefixes``, ``stem`` and ``suffixes``.

    With ``aggressive`` the single-letter prefixes and the inflectional endings are peeled too,
    which finds more matches and invents more of them. The default keeps the article, the
    preposition-plus-article forms and the pronoun suffixes, and leaves everything else alone.
    """
    if not isinstance(word, str):
        raise TypeError("segment() expects a str, got %s" % type(word).__name__)
    empty = {"prefixes": [], "stem": word, "suffixes": []}
    if len(word) < MIN_WORD:
        return empty
    matched = _match_prefix(word, aggressive)
    front = matched[0] if matched else []
    rest = word[len(matched[1]) :] if matched else word
    back = suffixes(rest, aggressive)
    stem = rest[: len(rest) - len("".join(back))] if back else rest
    if len(stem) < MIN_STEM:
        return empty
    return {"prefixes": front, "stem": stem, "suffixes": back}


def stem(word: str, aggressive: bool = False) -> str:
    """The stem of ``word``, which is what a search should index and match on."""
    return segment(word, aggressive)["stem"]


def strip_article(word: str) -> str:
    """Remove a leading ``ال`` and nothing else, which is the one rule worth having on its own."""
    if word.startswith("ال") and len(word) - 2 >= MIN_STEM:
        return word[2:]
    return word


def search_forms(word: str, aggressive: bool = False) -> list:
    """The forms of ``word`` worth indexing, longest first, with duplicates removed.

    The word itself, then the same word without its article, then without its conjunction, then
    the bare stem. Index all of them and a search for ``بيت`` finds ``وبيتهم``.
    """
    if not isinstance(word, str):
        raise TypeError("search_forms() expects a str, got %s" % type(word).__name__)
    if word == "":
        return []

    forms = [word]
    without_article = strip_article(word)
    if without_article != word:
        forms.append(without_article)
    if word[0] in "وف" and len(word) - 1 >= MIN_AFTER_LETTER:
        # Only when a real word is left behind: "وقت" must not also index as "قت".
        forms.append(word[1:])
    stemmed = stem(word, aggressive)
    if stemmed != word:
        forms.append(stemmed)
    seen = set()
    out = []
    for form in forms:
        if form and form not in seen:
            seen.add(form)
            out.append(form)
    return sorted(out, key=len, reverse=True)
