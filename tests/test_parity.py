"""Compare the output with the one of Python-Markdown."""

import re

import markdown
import mistune
import pytest

from mistune_compact_headings import compact_headings

DOCUMENTS = [
    *(f"{'#' * level}Title" for level in range(1, 10)),
    *(f"{'#' * level}Title{'#' * level}" for level in range(1, 10)),
    *(f"{'#' * level} Title" for level in range(1, 10)),
    *("#" * level for level in range(1, 10)),
    # Closing sequence
    "##Title ##",
    "#Title####",
    "#Title\t#",
    "#Title  ",
    "#Title# ",
    "##Title ## ",
    "#C# ##",
    "#A #b",
    "#A#b#",
    "####### A ##",
    # Escaped characters
    "\\#Title",
    "\\##Title",
    "#\\#Title",
    "#Title\\#",
    "#Title\\##",
    "#Title\\\\#",
    "#Title\\\\\\##",
    # Next to other blocks
    "text\n#Title",
    "text\n#Title\nmore\n##Section##\nmore",
    "#Title\n===",
    "Title\n===\n#Title",
    "#One\n##Two\n###Three",
    # Containers
    "- #Title\n- text",
    "1. #Title",
    "- text\n\n    #Title\n\n    text",
    "- text\n#Title",
    "> #Title",
    "> text\n> ##Title##\n> text",
    "> - #Title",
    # Code and HTML
    "    #Title",
    "text\n\n    #Title\n\n#Title",
    "`text\n#Title`",
    "<div>\n#Title\n</div>",
    # Content
    "#*Title* with [link](/url) and `code`",
    "#Žlutý",
    "#\u00a0Title",
    "#hashtag and more",
    "#123",
    "see issue\n#123",
    "#!/bin/sh",
    "text #Title",
]


def normalize(text):
    """Remove the differences in whitespace between both parsers."""
    return re.sub(r"\n+", "", text)


@pytest.mark.parametrize("text", DOCUMENTS, ids=repr)
def test_same_output(text):
    result = mistune.create_markdown(escape=False, plugins=[compact_headings])(text)
    assert normalize(result) == normalize(markdown.markdown(text))


def test_same_output_in_fenced_code():
    text = "```\n#Title\n```\n\n~~~\n##Title##\n~~~"
    result = mistune.create_markdown(plugins=[compact_headings])(text)
    assert normalize(result) == normalize(markdown.markdown(text, extensions=["fenced_code"]))
