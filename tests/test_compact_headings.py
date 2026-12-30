import mistune
import pytest
from mistune.block_parser import BlockParser

from mistune_compact_headings import CompactHeadingsPlugin, compact_headings


def convert(text, plugin=compact_headings, **kwargs):
    return mistune.create_markdown(plugins=[plugin], **kwargs)(text)


# Documents where the plugin must not change anything
UNCHANGED = [
    "# Title",
    "## Title ##",
    "###### Title",
    "#\tTitle",
    "# C#",
    "# C# {#csharp}",
    "# Title \\##",
    "# Title\\",
    "   # Title",
    "#",
    "## ",
    "### ###",
    "# 123",
    "text\n# Title\ntext",
    "- # Title\n  text\n- text\n# Title",
    "> text\n> # Title\n# Title",
    "```\n#Title\n```",
    "~~~\n#Title",
    "- text\n\n  ```\n  #Title\n  ```",
    "    #Title",
    "- text\n\n        #Title",
    "\\#Title",
    "text #Title",
    "<pre>\n#Title\n</pre>",
]


@pytest.mark.parametrize("text", UNCHANGED, ids=repr)
@pytest.mark.parametrize("ignore_digits", [False, True])
def test_unchanged(text, ignore_digits):
    plugin = CompactHeadingsPlugin(ignore_digits=ignore_digits)
    for renderer in ["html", "ast"]:
        assert convert(text, plugin, renderer=renderer) == mistune.create_markdown(renderer=renderer)(text)


def test_plugin_by_name():
    md = mistune.create_markdown(plugins=["mistune_compact_headings.compact_headings"])
    assert md("#Café\n##Größe##") == "<h1>Café</h1>\n<h2>Größe</h2>\n"


@pytest.mark.parametrize("level", range(1, 7))
def test_same_tokens(level):
    marker = "#" * level
    expected = mistune.create_markdown(renderer="ast")(f"{marker} Title")
    assert convert(f"{marker}Title", renderer="ast") == expected
    assert convert(f"{marker}Title{marker}", renderer="ast") == expected


def test_other_instances_are_not_affected():
    specification = dict(BlockParser.SPECIFICATION)
    rules = list(BlockParser.DEFAULT_RULES)
    before, md = mistune.create_markdown(), mistune.create_markdown()
    before("#Title")
    compact_headings(md)
    after = mistune.create_markdown()

    assert md("#Title") == "<h1>Title</h1>\n"
    assert before("#Title") == after("#Title") == mistune.html("#Title").rstrip() + "\n" == "<p>#Title</p>\n"
    assert BlockParser.SPECIFICATION == specification
    assert list(BlockParser.DEFAULT_RULES) == rules
    assert md.block.rules == after.block.rules


@pytest.mark.parametrize("text", ["#123", "###123", "######1", "#######1", "#1st place", "text\n#123"])
def test_ignore_digits(text):
    assert "<h" in convert(text)
    assert convert(text, CompactHeadingsPlugin(ignore_digits=True)) == f"<p>{text}</p>\n"


@pytest.mark.parametrize("text", ["#v1", "# 123", "#Title 123", "##-1", "#######v1"])
def test_ignore_digits_only_after_the_marker(text):
    result = convert(text, CompactHeadingsPlugin(ignore_digits=True))
    assert result == convert(text)
    assert result.startswith("<h")


def test_ignore_digits_in_list():
    plugin = CompactHeadingsPlugin(ignore_digits=True)
    assert convert("- text\n#123\n- text", plugin) == "<ul>\n<li>text\n#123</li>\n<li>text</li>\n</ul>\n"


# The same as `# Title`, unlike in Python-Markdown
@pytest.mark.parametrize(
    "text", [" #Title", "   #Title", ">  #Title", "> text\n#Title", "- text\n  #Title", "- a\n  - b\n    #Title"]
)
def test_same_position_as_with_space(text):
    assert convert(text) == mistune.html(text.replace("#", "# "))
    assert "<h1>Title</h1>" in convert(text)


def test_backslash_at_the_end():
    assert convert("#Title\\") == "<h1>Title\\</h1>\n"


def test_long_input():
    # Must not take quadratic time
    text = "#" * 200_000
    assert convert(text + "x") == f"<h6>{text[6:]}x</h6>\n"
    assert convert("#x" + "\\#" * 100_000).startswith("<h1>x#")
