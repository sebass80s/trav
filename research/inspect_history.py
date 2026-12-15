"""Inspect locally supplied Travscore HTML; no network requests.
Usage: python research/inspect_history.py saved_profile.html
Outputs field coverage, not predictions. Standard library only.
"""
import argparse
import json
from html.parser import HTMLParser
from pathlib import Path

class Tables(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tables = []
        self.table = self.row = self.cell = None
    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self.table = []
        elif tag == "tr" and self.table is not None:
            self.row = []
        elif tag in ("td", "th") and self.row is not None:
            self.cell = []
    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)
    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.cell is not None:
            self.row.append(" ".join("".join(self.cell).split()))
            self.cell = None
        elif tag == "tr" and self.row is not None:
            self.table.append(self.row)
            self.row = None
        elif tag == "table" and self.table is not None:
            self.tables.append(self.table)
            self.table = None

FIELDS = ["Datum", "Bana", "Lopp", "Distans", "Start", "Spår",
          "Kusk", "Tränare", "Odds", "Km-tid", "Pl", "Pris"]
MISSING = {"", "-", "–", "—", "?"}

def inspect(html):
    parser = Tables()
    parser.feed(html)
    candidates = [t for t in parser.tables if t and {"Datum", "Bana", "Km-tid"}.issubset(t[0])]
    if len(candidates) != 1:
        raise ValueError("Expected exactly one history table; inspect source structure")
    header, *rows = candidates[0]
    if len(set(header)) != len(header) or any(len(r) != len(header) for r in rows):
        raise ValueError("Ambiguous table structure")
    return {"rows": len(rows), "fields": {
        f: {"present": f in header, "nonmissing": sum(r[header.index(f)] not in MISSING for r in rows) if f in header else 0}
        for f in FIELDS}}

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("html", type=Path)
    args = p.parse_args()
    print(json.dumps(inspect(args.html.read_text(encoding="utf-8")), ensure_ascii=False, indent=2))
