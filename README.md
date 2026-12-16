# doc-bibtex-toolkit

Pure-Python BibTeX parser, deduplicator, canonical formatter, and APA/IEEE citation renderer. Written in Python for document parsing, diffing, and publishing, it runs locally and its test suite is fully testable offline.

## Problem

Reference lists accumulate duplicates and inconsistent formatting. This toolkit parses entries with nested-brace values, dedupes by DOI/title, and renders citations in both styles.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Render APA citations:

```bash
doc-bibtex-toolkit cite refs.bib --style apa
```

3. Dedupe and reformat:

```bash
doc-bibtex-toolkit format refs.bib --output clean.bib
```

## Architecture

Parsing handles braced (nested, stripped), quoted, and bare values. Dedupe keys on DOI then normalized title. Authors render as APA `Last, I.` lists or IEEE initial-first forms.

## Usage

```python
from doc_bibtex_toolkit import parse_bibtex, render_apa

for entry in parse_bibtex(text):
    print(render_apa(entry))
```

CLI commands: `parse FILE`, `format FILE [--output FILE]`, and `cite FILE [--style apa|ieee]`.

## License

Apache-2.0. See [LICENSE](LICENSE).
