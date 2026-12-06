"""Command line entry point.

    shamy-taqsim "وبيتهم"            the pieces, as JSON
    shamy-taqsim --stem "وبيتهم"     the stem alone
    shamy-taqsim --forms "وبيتهم"    every form worth indexing, one per line
    shamy-taqsim --stem --aggressive "بالمدرسة"
"""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__, search_forms, segment, stem


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="shamy_taqsim",
        description="Split an Arabic word into its prefixes, its stem and its suffixes.",
    )
    parser.add_argument("text", nargs="*", help="the word to split; reads standard input when empty")
    parser.add_argument("--stem", action="store_true", help="print the stem only")
    parser.add_argument("--forms", action="store_true", help="print every form worth indexing")
    parser.add_argument("--aggressive", action="store_true", help="also peel the single-letter prepositions and the inflectional endings")
    parser.add_argument("--version", action="version", version="shamy-taqsim " + __version__)
    args = parser.parse_args(argv)

    word = " ".join(args.text) if args.text else sys.stdin.read().strip()
    if not word:
        parser.error("nothing to split: pass a word or pipe it in")

    if args.forms:
        result = "\n".join(search_forms(word, aggressive=args.aggressive))
    elif args.stem:
        result = stem(word, aggressive=args.aggressive)
    else:
        result = json.dumps(segment(word, aggressive=args.aggressive), ensure_ascii=False, indent=2)
    sys.stdout.write(result if result.endswith("\n") else result + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
