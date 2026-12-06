# Changelog

## 0.1.0

- `segment()`, `stem()`, `prefixes()`, `suffixes()` and `strip_article()` split an Arabic word into
  its clitics and its stem, longest-first, with a length floor on every peel.
- `search_forms()` returns the forms worth indexing: the word, without its article, without its
  conjunction, and the bare stem.
- A conservative default profile, and `aggressive=True` for the single-letter prepositions and the
  inflectional endings.
- `shamy-taqsim` on the command line: the pieces as JSON, `--stem`, `--forms`, `--aggressive`, and
  standard input when no word is given.
- 33 tests, on Python 3.8 and 3.12, Linux and Windows.
