from typing import TYPE_CHECKING, Match

if TYPE_CHECKING:
    from mistune.block_parser import BlockParser
    from mistune.core import BlockState
    from mistune.markdown import Markdown

__all__ = ["CompactHeadingsPlugin", "compact_headings"]


class CompactHeadingsPlugin:
    """A configurable plugin to accept headings without a space after the ``#``::

        import mistune
        from mistune_compact_headings import CompactHeadingsPlugin

        md = mistune.create_markdown(plugins=[CompactHeadingsPlugin(ignore_digits=True)])

    An instance holds no document state, so it may be shared by many ``Markdown``
    instances.

    :param ignore_digits: don't convert lines such as ``#123``, where a digit follows
        the ``#``. ``# 123`` is still a heading.
    """

    #: The ``atx_heading`` rule of mistune, without the space. It must start with the
    #: same indentation, as the list parser replaces that part.
    PATTERN = r"^ {0,3}(?P<atx_1>#{1,6})(?P<atx_2>.*?)$"
    PATTERN_IGNORE_DIGITS = r"^ {0,3}(?P<atx_1>#{1,6})(?!#*[0-9])(?P<atx_2>.*?)$"

    def __init__(self, *, ignore_digits: bool = False) -> None:
        self.ignore_digits = ignore_digits

    def __call__(self, md: "Markdown") -> None:
        # Replaces the rule in this parser only, and keeps its position
        pattern = self.PATTERN_IGNORE_DIGITS if self.ignore_digits else self.PATTERN
        md.block.register("atx_heading", pattern, self.parse_heading)

    def parse_heading(self, block: "BlockParser", m: Match[str], state: "BlockState") -> int:
        """Parse a heading, with or without a space after the ``#``."""
        text = m.group("atx_2")
        if not text or text[0] in " \t":
            return block.parse_atx_heading(m, state)

        token = {
            "type": "heading",
            "text": self.remove_closing_hashes(text).strip(),
            "attrs": {"level": len(m.group("atx_1"))},
            "style": "atx",
        }
        state.append_token(token)
        return m.end() + 1

    def remove_closing_hashes(self, text: str) -> str:
        """Remove the ``#`` at the end, which don't need a space before them either.
        The first one is kept if it is escaped."""
        result = text.rstrip("#")
        backslashes = len(result) - len(result.rstrip("\\"))
        if result != text and backslashes % 2:
            result += "#"
        return result


def compact_headings(md: "Markdown") -> None:
    """A mistune plugin to accept headings without a space after the ``#``, as
    Python-Markdown does.

    Here is an example:

    .. code-block:: text

        #Title

        ##Section##

    It will be converted into HTML:

    .. code-block:: html

        <h1>Title</h1>
        <h2>Section</h2>

    :param md: Markdown instance
    """
    CompactHeadingsPlugin()(md)
