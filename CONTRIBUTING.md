# Contributing

Thanks for looking. This is a small library, and small changes are welcome.

## Setting up

```
git clone https://github.com/omarelshamy25x/shamy-taqsim.git
cd shamy-taqsim
python -m pip install pytest
pytest -q
```

Python 3.8 and up, standard library only. A dependency is a decision, not a detail: open an issue
before adding one.

## What makes a good change

1. **A word that is wrong today.** Say which word, what it returns, and what it should return.
2. **A test that fails before your change.** A table row in `tests/test_taqsim.py` is usually enough.
3. **A comment saying why.** Every length floor in `shamy_taqsim/_segments.py` is there to stop a
   specific wrong split; if you move one, say which word it protects.
4. **Say what you did not run.** If you could not run the tests on Windows, say so.

## What will not be merged

- A rule that peels more by default without a test showing the word it protects.
- A lexicon, a corpus or a dependency.
- Copied code or word lists from another project, whatever its licence.
- Anything that names a person.

## After you open a pull request

It gets reviewed the same day. The owner merges working pull requests with a merge commit, so your
commit stays under your name.

Prepared with AI assistance.
