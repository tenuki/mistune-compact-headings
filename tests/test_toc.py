"""Use it along with mistune-toc, which is only installed in the ``integration`` group."""

import itertools

import mistune
import pytest

from mistune_compact_headings import compact_headings

mistune_toc = pytest.importorskip("mistune_toc")

PLUGINS = [compact_headings, mistune_toc.toc, mistune_toc.heading_attrs]


@pytest.mark.parametrize("plugins", list(itertools.permutations(PLUGINS)))
def test_same_as_with_space(plugins):
    text = "[TOC]\n\n#Café {#id}\n\n##Größe##\n\n> ##Other ## { .a data-toc-label='B' }\n"
    md = mistune.create_markdown(plugins=plugins)
    result = md(text)
    expected = mistune.create_markdown(plugins=["mistune_toc.toc", "mistune_toc.heading_attrs"])

    assert '<h1 id="id">Café</h1>\n<h2 id="groe">Größe</h2>\n' in result
    assert result == expected("[TOC]\n\n# Café {#id}\n\n## Größe ##\n\n> ## Other ## { .a data-toc-label='B' }\n")
    assert md.toc_tokens == expected.toc_tokens
    assert [child["name"] for child in md.toc_tokens[0]["children"]] == ["Größe", "B"]


def test_closing_hashes_before_attributes():
    # Documented difference: heading_attrs only removes them after a space
    md = mistune.create_markdown(plugins=PLUGINS)
    assert md("#Title# {#id}") == '<h1 id="id">Title#</h1>\n'
