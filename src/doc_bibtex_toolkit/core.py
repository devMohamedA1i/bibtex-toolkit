"""BibTeX parsing, deduplication, formatting, and citation rendering."""

from __future__ import annotations

import re

ENTRY_RE = re.compile(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", re.S)


def _read_value(text, pos):
    pos_skip = pos
    while pos_skip < len(text) and text[pos_skip] in " \t\r\n":
        pos_skip += 1
    if pos_skip < len(text) and text[pos_skip] == "{":
        depth = 0
        start = pos_skip + 1
        i = pos_skip
        while i < len(text):
            if text[i] == "{":
                depth += 1
            elif text[i] == "}":
                depth -= 1
                if depth == 0:
                    return text[start:i], i + 1
            i += 1
        raise ValueError("unterminated braced value")
    if pos_skip < len(text) and text[pos_skip] == '"':
        end = text.find('"', pos_skip + 1)
        if end == -1:
            raise ValueError("unterminated quoted value")
        return text[pos_skip + 1 : end], end + 1
    end_match = re.match(r"[^,}\s]+", text[pos_skip:])
    if not end_match:
        return "", pos_skip
    return end_match.group(0), pos_skip + end_match.end()


def parse_bibtex(text):
    entries = []
    pos = 0
    source = str(text)
    while True:
        match = ENTRY_RE.search(source, pos)
        if not match:
            break
        entry_type = match.group(1).lower()
        key = match.group(2).strip()
        pos = match.end()
        fields = {}
        while pos < len(source):
            while pos < len(source) and source[pos] in " \t\r\n,":
                pos += 1
            if pos < len(source) and source[pos] == "}":
                pos += 1
                break
            name_match = re.match(r"([A-Za-z][\w-]*)\s*=", source[pos:])
            if not name_match:
                break
            field = name_match.group(1).lower()
            pos += name_match.end()
            value, pos = _read_value(source, pos)
            fields[field] = " ".join(value.replace("{", "").replace("}", "").split())
            while pos < len(source) and source[pos] in " \t\r\n":
                pos += 1
            if pos < len(source) and source[pos] == ",":
                pos += 1
        entries.append({"type": entry_type, "key": key, "fields": fields})
    return entries


def _normalize_title(title):
    return re.sub(r"[^a-z0-9]+", "", str(title or "").lower())


def deduplicate(entries):
    seen = {}
    unique, duplicates = [], []
    for entry in entries or []:
        fields = entry.get("fields", {})
        doi = str(fields.get("doi", "")).strip().lower()
        title_key = _normalize_title(fields.get("title", ""))
        fingerprint = doi or title_key
        if fingerprint and fingerprint in seen:
            duplicates.append(entry)
            continue
        if fingerprint:
            seen[fingerprint] = entry
        unique.append(entry)
    return {"unique": unique, "duplicates": duplicates}


def format_bibtex(entries, sort_keys=True):
    chunks = []
    for entry in entries or []:
        fields = entry.get("fields", {})
        names = sorted(fields) if sort_keys else list(fields)
        lines = [f"@{entry.get('type', 'misc')}{{{entry.get('key', '')},"]
        for name in names:
            lines.append(f"  {name} = {{{fields[name]}}},")
        lines.append("}")
        chunks.append("\n".join(lines))
    return "\n\n".join(chunks) + ("\n" if chunks else "")


def _authors(fields, style):
    raw = str(fields.get("author", ""))
    names = [n.strip() for n in raw.split(" and ") if n.strip()]
    rendered = []
    for name in names:
        if "," in name:
            last, first = [p.strip() for p in name.split(",", 1)]
        else:
            parts = name.split()
            last = parts[-1] if parts else name
            first = " ".join(parts[:-1])
        initials = " ".join(f"{p[0]}." for p in first.split() if p)
        if style == "apa":
            rendered.append(f"{last}, {initials}".strip())
        else:
            rendered.append(f"{initials} {last}".strip())
    if style == "apa" and len(rendered) > 1:
        return ", ".join(rendered[:-1]) + ", & " + rendered[-1]
    if style == "ieee" and len(rendered) > 1:
        return ", ".join(rendered[:-1]) + ", and " + rendered[-1]
    return rendered[0] if rendered else ""


def render_apa(entry):
    fields = entry.get("fields", {})
    year = fields.get("year", "n.d.")
    title = fields.get("title", "").rstrip(".")
    journal = fields.get("journal") or fields.get("booktitle") or ""
    doi = fields.get("doi", "")
    text = f"{_authors(fields, 'apa')} ({year}). {title}."
    if journal:
        text += f" {journal}."
    if doi:
        text += f" https://doi.org/{doi}"
    return text


def render_ieee(entry):
    fields = entry.get("fields", {})
    title = fields.get("title", "").rstrip(".")
    journal = fields.get("journal") or fields.get("booktitle") or ""
    year = fields.get("year", "")
    text = f'{_authors(fields, "ieee")}, "{title},"'
    if journal:
        text += f" {journal},"
    if year:
        text += f" {year}."
    return text
