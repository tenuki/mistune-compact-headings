# mistune-compact-headings

A plugin for [mistune](https://mistune.lepture.com/) 3 to accept headings without a space after
the `#`, as [Python-Markdown](https://python-markdown.github.io/) does:

```markdown
#Title

##Section##
```

```html
<h1>Title</h1>
<h2>Section</h2>
```

mistune follows CommonMark, where those lines are plain text.

```
pip install mistune-compact-headings
```

Requires Python 3.11+ and mistune 3.2.1+.

## Usage

```python
import mistune

md = mistune.create_markdown(plugins=["mistune_compact_headings.compact_headings"])
print(md("#Title"))
```

Only that `Markdown` instance is affected. Headings with a space are parsed by mistune, as usual,
and nothing changes in code blocks. To start a line with a `#` that isn't a heading, escape it:
`\#text`.

The tokens are the same `heading` tokens of mistune, so other plugins work with them, such as those
of mistune-toc: `#Title {#id}`.

## Hashtags and issue numbers

As in Python-Markdown, **any line that starts with a `#` becomes a heading**, even in the middle of
a paragraph:

```markdown
This was fixed in
#123, see also
#hashtag
```

Here `#123, see also` and `#hashtag` are both `<h1>`. For documents with references such as `#123`,
set `ignore_digits` to leave as text the lines where a digit follows the `#`:

```python
from mistune_compact_headings import CompactHeadingsPlugin

md = mistune.create_markdown(plugins=[CompactHeadingsPlugin(ignore_digits=True)])
```

| Option | Default | Description |
| --- | --- | --- |
| `ignore_digits` | `False` | Don't convert `#123`, `##1st`... `# 123` is still a heading. |

There is no option for `#hashtag`, as it can't be told apart from a heading.

## More than six `#`

The result is that of Python-Markdown: a level 6 heading, with the other `#` as part of its text.
In mistune these lines are plain text, with or without a space, so this is the only case where the
plugin also changes lines with a space.

| Markdown | HTML |
| --- | --- |
| `#######Title` | `<h6>#Title</h6>` |
| `####### Title` | `<h6># Title</h6>` |
| `#######` | `<h6></h6>` |

## Differences with Python-Markdown

- Headings with a space keep the rules of mistune. For instance, `# C#` is "C#" and not "C", while
  `#C#` is "C" in both.
- Compact headings are accepted in the same places as those with a space in mistune: indented up to
  three spaces, and in the lines after the text of a list item (`- text`, then `  #Title`). In
  Python-Markdown those are text.
- In `> text` followed by `#Title`, without a `>`, the heading is part of the quote, as mistune does
  with `# Title`.
- `#Title\`, with a backslash at the end of the line, is a heading. In Python-Markdown it is text.
- `#Title# {#id}`, with the `heading_attrs` plugin of mistune-toc, keeps the `#` after the title.
  Write `#Title # {#id}` to remove it.

## Development

Expects a checkout of mistune-toc in `../mistune-toc`, for the integration tests.

```
uv run --group dev pytest
uv run --group dev ruff check .
uv run --group dev mypy
```

`tests/test_parity.py` compares the output with that of Python-Markdown.

## License

BSD-3-Clause. See [LICENSE](LICENSE).
