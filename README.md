# shamy-taqsim

[![PyPI version](https://img.shields.io/pypi/v/shamy-taqsim.svg)](https://pypi.org/project/shamy-taqsim/)
[![Python versions](https://img.shields.io/pypi/pyversions/shamy-taqsim.svg)](https://pypi.org/project/shamy-taqsim/)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![tests](https://github.com/omarelshamy25x/shamy-taqsim/actions/workflows/tests.yml/badge.svg)](https://github.com/omarelshamy25x/shamy-taqsim/actions/workflows/tests.yml)
[![docs](https://img.shields.io/badge/docs-shamy%20hub-d7613c)](https://omarelshamy25x.github.io/shamy/)

Peel the clitics off an Arabic word so search can match the stem.

فصل السوابق واللواحق عن الكلمة العربية حتى يطابق البحث جذرها.

Arabic attaches its article, its conjunction and its prepositions to the front of a word, and its
pronouns to the back. `وبيتهم` is *and* + *house* + *their*. A search index that treats it as one
string never matches a document that says `بيت`.

```python
>>> from shamy_taqsim import segment, stem, search_forms
>>> segment("وبيتهم")
{'prefixes': ['و'], 'stem': 'بيت', 'suffixes': ['هم']}
>>> stem("بالمدرسة")
'مدرسة'
>>> search_forms("والطلاب")
['والطلاب', 'الطلاب', 'طلاب']
```

## Install

```
pip install shamy-taqsim
```

Or clone it and `pip install -e .` if you want to work on it.

Python 3.8 and up, standard library only, no dependencies.

The other libraries in this family: shamy-arabic-nlp (normalization and Arabizi), shamy-huruf (spelling folding), shamy-tashkeel (vowel marks), shamy-tashih (typo repair), shamy-tarqim (punctuation), shamy-taqsim (clitics), shamy-arqam (digits and numbers), shamy-hijri (Umm al-Qura dates), shamy-waqt (relative time), shamy-jadwal (tables).

## What it does

- `segment(word)` splits a word into `prefixes`, `stem` and `suffixes`.
- `stem(word)` returns just the stem, which is what you index and match on.
- `search_forms(word)` returns every form worth indexing, longest first: the word, the word without
  its article, without its conjunction, and the bare stem. Index them all and `بيت` finds `وبيتهم`.
- `strip_article(word)`, `prefixes(word)` and `suffixes(word)` when you want one piece alone.

Command line:

```
$ shamy-taqsim "وبيتهم"
{
  "prefixes": ["و"],
  "stem": "بيت",
  "suffixes": ["هم"]
}
$ shamy-taqsim --stem "بالمدرسة"
مدرسة
$ shamy-taqsim --forms "والطلاب"
والطلاب
الطلاب
طلاب
```

## The two profiles

The default is conservative. It peels the article (`ال`) and the forms that end in it (`بال`,
`كال`, `وال`, `فال`, `لل`), the conjunction (`و`, `ف`), and the pronoun suffixes (`هم`, `ها`,
`كم`, `نا`, `ه`, `ك`, `ي`, and the rest of that closed set). It leaves the single-letter
prepositions (`ب`, `ك`, `ل`) and the inflectional endings (`ة`, `ات`, `ون`, `ين`, `وا`) alone,
because taking them off changes the word rather than revealing it: `مدرسة` is not `مدرس`.

`aggressive=True` peels those too. It finds more matches and it invents more of them. Use it when
recall matters more than precision, and check the result.

Every peel has a length floor: a prefix is only taken when a stem is left behind it, a
single-letter prefix needs four letters after it, and a stem is never shorter than three.

## What this does not do

- **It is not a morphological analyser.** There is no lexicon here and no root extraction. It knows
  the closed sets of clitics and applies them. A word whose first letter looks like a preposition
  can be peeled wrongly, which is why the default profile is the careful one.
- **It does not normalise the letters.** `أحمد` and `احمد`, `مدرسة` and `مدرسه` are different
  strings to this library and stay different. Normalisation belongs to `shamy-arqam` or to your
  index.
- **It does not handle the broken plurals or the verb conjugations.** `كتب` and `كتاب` share a root
  and nothing here knows it.
- **It is not a tokenizer.** Give it one word at a time; splitting a sentence is someone else's job.
- **`لل` loses its length.** `للطلاب` comes back as `ل` + `ال` + `طلاب`, which is what it is, but
  the written form absorbed the article's alef, so do not reconstruct the original by joining the
  pieces back together.

## Tests

```
python -m pip install pytest
pytest -q
```

## License

MIT.
