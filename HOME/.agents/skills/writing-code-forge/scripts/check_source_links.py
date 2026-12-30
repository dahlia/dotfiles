# /// script
# requires-python = ">=3.10"
# dependencies = ["markdown-it-py>=3,<5"]
# ///

"""Flag Markdown paragraphs that may contain detached source links."""

import argparse
from pathlib import Path
import re
import sys

from markdown_it import MarkdownIt
from markdown_it.token import Token


LINK = "\ufffc"
SENTENCE_END = r"""[.!?…。！？][”’"'）)\]]*"""
LINK_SUFFIX = rf"[\s({LINK}（,，、;；)）.!?。！？]*"
TRAILING_LINK = re.compile(
    rf"(?:{SENTENCE_END}\s+|[。！？]\s*)[(（]?\s*{LINK}{LINK_SUFFIX}$"
)
LINK_ONLY = re.compile(rf"[(（]?\s*{LINK}{LINK_SUFFIX}$")
FRONTMATTER = re.compile(r"\A---[ \t]*\n.*?^(?:---|\.\.\.)[ \t]*(?:\n|$)", re.M | re.S)


def paragraph_text(tokens: list[Token]) -> str:
    """Represent each link with a marker and keep the surrounding prose."""
    parts = []
    inside_link = False
    for token in tokens:
        if token.type == "link_open":
            parts.append(LINK)
            inside_link = True
        elif token.type == "link_close":
            inside_link = False
        elif not inside_link:
            if token.type in {"text", "code_inline"}:
                parts.append(token.content)
            elif token.type in {"softbreak", "hardbreak"}:
                parts.append("\n")
            elif token.type == "image":
                parts.append(token.content)
    return "".join(parts).strip()


def suspect_paragraphs(markdown: str) -> list[tuple[int, int]]:
    # Keep source line numbers when removing a forge draft's YAML header.
    body = FRONTMATTER.sub(lambda match: "\n" * match[0].count("\n"), markdown)
    tokens = MarkdownIt("commonmark").parse(body)
    suspects = []
    previous_index = -4
    previous_text = ""
    for index, token in enumerate(tokens):
        if token.type != "paragraph_open" or token.map is None:
            continue
        prose = paragraph_text(tokens[index + 1].children or [])
        # Adjacent paragraphs have only the previous inline and close tokens
        # between their opening tokens. A new list item or section adds tokens.
        after_prose = (
            index == previous_index + 3
            and re.search(rf"{SENTENCE_END}$", previous_text)
            and not LINK_ONLY.fullmatch(previous_text)
        )
        if TRAILING_LINK.search(prose) or (after_prose and LINK_ONLY.fullmatch(prose)):
            start, end = token.map
            suspects.append((start + 1, end))
        previous_index, previous_text = index, prose
    return suspects


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("draft", type=Path)
    args = parser.parse_args()
    try:
        suspects = suspect_paragraphs(args.draft.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeError) as error:
        print(error, file=sys.stderr)
        return 2

    for start, end in suspects:
        location = str(start) if start == end else f"{start}-{end}"
        print(f"{args.draft}:{location}: possible detached source link")
    return int(bool(suspects))


if __name__ == "__main__":
    sys.exit(main())
