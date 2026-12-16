"""BibTeX toolkit."""

from .core import deduplicate, format_bibtex, parse_bibtex, render_apa, render_ieee

__version__ = "0.1.0"
__all__ = ["deduplicate", "format_bibtex", "parse_bibtex", "render_apa", "render_ieee"]
