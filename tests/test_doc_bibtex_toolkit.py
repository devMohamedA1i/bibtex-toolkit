from doc_bibtex_toolkit import deduplicate, format_bibtex, parse_bibtex, render_apa, render_ieee
from doc_bibtex_toolkit.cli import main

BIB = (
    "@article{smith2026,\n"
    "  author = {Smith, Jane and Doe, John},\n"
    "  title = {Deep {Learning} Methods},\n"
    "  journal = {J. ML},\n"
    "  year = {2026},\n"
    "  doi = {10.1000/xyz}\n"
    "}\n"
    "@article{smith2026dup,\n"
    "  author = {Smith, Jane},\n"
    "  title = {Deep Learning Methods},\n"
    "  doi = {10.1000/xyz}\n"
    "}\n"
)


def test_parse_dedupe_render():
    entries = parse_bibtex(BIB)
    assert len(entries) == 2
    assert entries[0]["fields"]["title"] == "Deep Learning Methods"
    result = deduplicate(entries)
    assert len(result["unique"]) == 1
    assert len(result["duplicates"]) == 1
    apa = render_apa(result["unique"][0])
    assert "Smith, J." in apa and "doi.org/10.1000/xyz" in apa
    assert render_ieee(result["unique"][0]).startswith("J. Smith")


def test_format_roundtrip():
    entries = parse_bibtex(BIB)
    formatted = format_bibtex(entries)
    assert parse_bibtex(formatted)[0]["key"] == "smith2026"


def test_cli(tmp_path, capsys):
    bib = tmp_path / "refs.bib"
    bib.write_text(BIB)
    assert main(["cite", str(bib), "--style", "apa"]) == 0
    assert "Smith" in capsys.readouterr().out
