#!/usr/bin/env python3
"""Convert CSV, TSV, or pasted spreadsheet rows to a Markdown table, and back.

Standard library only. Reads a file path argument or stdin.

  mdtable.py to-md data.csv            CSV or TSV to Markdown
  mdtable.py to-md --align l,r,c       set column alignment by hand
  mdtable.py to-md --no-header         first row is data, invent headers
  mdtable.py to-csv table.md           Markdown table back to CSV

Cells containing a pipe character are escaped as \\| in Markdown.
Line breaks inside a cell become <br> in Markdown and real line breaks
again in CSV. Warnings about tables too wide to read go to stderr.
"""
import csv
import io
import re
import sys

MAX_COLS = 6
MAX_WIDTH = 120


def read_input(args):
    paths = [a for a in args if not a.startswith("--")]
    if paths:
        with open(paths[0], newline="", encoding="utf-8") as f:
            return f.read()
    return sys.stdin.read()


def parse_delimited(text):
    """Return rows from CSV or TSV text. Tabs win if the first line has any."""
    first = text.splitlines()[0] if text.splitlines() else ""
    delim = "\t" if "\t" in first else ","
    reader = csv.reader(io.StringIO(text), delimiter=delim)
    rows = [row for row in reader if any(cell.strip() for cell in row)]
    return rows


def escape_cell(cell):
    cell = cell.strip()
    cell = cell.replace("|", "\\|")
    cell = re.sub(r"\r\n|\r|\n", "<br>", cell)
    return cell


def is_number(text):
    try:
        float(text.replace(",", "").replace("%", "").strip())
        return True
    except ValueError:
        return False


def auto_align(rows):
    """Right-align columns where most data cells are numbers, else left."""
    aligns = []
    for col in range(len(rows[0])):
        cells = [r[col] for r in rows[1:] if col < len(r) and r[col].strip()]
        numeric = sum(1 for c in cells if is_number(c))
        aligns.append("r" if cells and numeric >= len(cells) / 2 else "l")
    return aligns


def to_markdown(rows, aligns=None, header=True):
    if not rows:
        return "", ["no rows found in the input"]
    width = max(len(r) for r in rows)
    rows = [r + [""] * (width - len(r)) for r in rows]
    warnings = []
    if not header:
        rows = [[f"Column {i + 1}" for i in range(width)]] + rows
    if aligns is None:
        aligns = auto_align(rows)
    if len(aligns) < width:
        aligns = aligns + ["l"] * (width - len(aligns))

    escaped = [[escape_cell(c) for c in r] for r in rows]
    widths = [max(len(r[i]) for r in escaped) for i in range(width)]
    widths = [max(w, 3) for w in widths]

    def render(cells):
        parts = []
        for i, cell in enumerate(cells):
            if aligns[i] == "r":
                parts.append(cell.rjust(widths[i]))
            elif aligns[i] == "c":
                parts.append(cell.center(widths[i]))
            else:
                parts.append(cell.ljust(widths[i]))
        return "| " + " | ".join(parts) + " |"

    sep_cells = []
    for i in range(width):
        if aligns[i] == "r":
            sep_cells.append("-" * (widths[i] - 1) + ":")
        elif aligns[i] == "c":
            sep_cells.append(":" + "-" * (widths[i] - 2) + ":")
        else:
            sep_cells.append("-" * widths[i])
    lines = [render(escaped[0]), "| " + " | ".join(sep_cells) + " |"]
    lines += [render(r) for r in escaped[1:]]

    total = max(len(line) for line in lines)
    if width > MAX_COLS:
        warnings.append(
            f"{width} columns is a lot for Markdown. Past {MAX_COLS} columns "
            "most readers scroll sideways. Consider splitting the table or "
            "dropping columns readers do not need.")
    if total > MAX_WIDTH:
        warnings.append(
            f"the widest line is {total} characters. Past about {MAX_WIDTH} "
            "the table is hard to scan and hard to edit by hand. Shorten cell "
            "text or move detail into notes below the table.")
    long_cells = [(r, c) for r, row in enumerate(rows) for c, cell in enumerate(row)
                  if len(cell) > 60]
    if long_cells:
        warnings.append(
            f"{len(long_cells)} cell(s) run over 60 characters. Long prose "
            "reads badly in a table cell. Consider a list instead.")
    return "\n".join(lines) + "\n", warnings


def split_md_row(line):
    """Split a Markdown table row on unescaped pipes."""
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|") and not line.endswith("\\|"):
        line = line[:-1]
    cells, cur, i = [], "", 0
    while i < len(line):
        if line[i] == "\\" and i + 1 < len(line) and line[i + 1] == "|":
            cur += "|"
            i += 2
        elif line[i] == "|":
            cells.append(cur.strip())
            cur = ""
            i += 1
        else:
            cur += line[i]
            i += 1
    cells.append(cur.strip())
    return [re.sub(r"<br\s*/?>", "\n", c) for c in cells]


def to_csv(text):
    rows = []
    for line in text.splitlines():
        if "|" not in line:
            continue
        if re.fullmatch(r"[\s|:\-]+", line):
            continue  # separator row
        rows.append(split_md_row(line))
    out = io.StringIO()
    csv.writer(out).writerows(rows)
    return out.getvalue(), ([] if rows else ["no Markdown table rows found"])


def main(argv):
    if len(argv) < 2 or argv[1] not in ("to-md", "to-csv"):
        print(__doc__.strip(), file=sys.stderr)
        return 2
    mode, args = argv[1], argv[2:]
    aligns = None
    header = "--no-header" not in args
    for a in args:
        if a.startswith("--align="):
            aligns = [c for c in a.split("=", 1)[1].replace(",", "") if c in "lcr"]
    args = [a for a in args if not a.startswith("--align")]
    text = read_input(args)
    if mode == "to-md":
        result, warnings = to_markdown(parse_delimited(text), aligns, header)
    else:
        result, warnings = to_csv(text)
    for w in warnings:
        print("warning: " + w, file=sys.stderr)
    sys.stdout.write(result)
    return 0 if result else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
