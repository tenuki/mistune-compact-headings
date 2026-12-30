"""
mistune_compact_headings
~~~~~~~~~~~~~~~~~~~~~~~~

A plugin for mistune to accept headings without a space after the ``#``, as
Python-Markdown does.
"""

from .plugin import CompactHeadingsPlugin, compact_headings

__all__ = ["CompactHeadingsPlugin", "compact_headings"]

__version__ = "0.1.0"
