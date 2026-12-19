---
name: markdown-table-builder
description: Turn CSV, TSV, or rows pasted from a spreadsheet into a clean Markdown table with sensible column alignment, and turn a Markdown table back into CSV. Use when someone has tabular data for a README, issue, wiki page, or notes and does not want to type pipes and dashes by hand, or when a Markdown table needs to go back into a spreadsheet.
---

# Markdown Table Builder

Hand-typed Markdown tables break in predictable ways. A cell contains
a pipe character and the row splits in the wrong place. A number column
is left-aligned and hard to compare. The table is nine columns wide and
nobody can read it without scrolling sideways. This skill converts the
data properly and says so when the result is too wide to be useful.

## When to use it

- The user pastes rows from a spreadsheet, or gives CSV or TSV text,
  and wants a Markdown table for a README, issue, pull request, wiki,
  or notes.
- The user has a Markdown table and wants CSV back, for a spreadsheet
  or a script.
- The user has a table that renders badly and wants to know why.

Do not use it for layout. Markdown tables are for data with rows and
columns. If the content is prose, a list reads better, and this skill
says so when cells run long.

## What you need from the user

- The data, pasted as text, or a file if the agent can read files.
- Whether the first row is a header. Assume yes unless the first row is
  clearly data.
- Where the table will live, if known. A README on a wide screen
  tolerates more width than a phone-width wiki page.

If the paste looks like spreadsheet rows, it is tab-separated. If it
has commas and quoted fields, it is CSV. The included script detects
which by looking for tabs in the first line.

## How to work

1. Run the included script instead of converting by eye. It handles
   quoting, escaping, and alignment exactly:

   ```
   python3 scripts/mdtable.py to-md data.csv
   python3 scripts/mdtable.py to-md < pasted.tsv
   python3 scripts/mdtable.py to-csv table.md
   ```

   It needs nothing beyond Python 3.

2. Check the alignment. Columns where most cells are numbers are
   right-aligned automatically, because numbers compare better that
   way. Override with `--align=l,r,c` (left, right, center) when the
   user wants something specific, for example a centered status column.

3. Read the warnings. The script warns on stderr when the table has
   more than 6 columns, when the widest line passes about 120
   characters, or when cells run over 60 characters. Pass the warning
   on with a concrete suggestion: drop a column, split the table, or
   move detail into notes below it. Do not silently ship a table the
   reader has to scroll sideways to finish.

4. Show the table in a code block so the user can copy it as-is, and
   say in one line what was done: how many rows, which columns were
   right-aligned, anything escaped.

## Rules the conversion follows

- A pipe inside a cell is escaped as `\|`, so the row does not split.
- A line break inside a cell becomes `<br>`, which renders as a break
  in GitHub-style Markdown and converts back to a real break in CSV.
- Commas inside quoted CSV fields stay inside the cell. Quoting is
  handled by a real CSV parser, not by splitting on commas.
- Ragged rows are padded with empty cells so every row has the same
  number of columns.
- With `--no-header`, headers are invented as Column 1, Column 2, and
  so on. Tell the user, so they can rename them.

## Example

Input CSV, note the quoted comma, the pipe, and the two-line cell:

```
Item,Qty,Price,Note
"Coffee, ground 250g",12,8.50,"Restock | weekly"
Tea (green),4,5.25,"Two lines
in one cell"
Sugar 1kg,20,1.10,
```

Output:

```
| Item                | Qty | Price | Note                     |
| ------------------- | --: | ----: | ------------------------ |
| Coffee, ground 250g |  12 |  8.50 | Restock \| weekly        |
| Tea (green)         |   4 |  5.25 | Two lines<br>in one cell |
| Sugar 1kg           |  20 |  1.10 |                          |
```

Qty and Price are right-aligned because they are numeric. Converting
that table back with `to-csv` restores the comma field, the pipe, and
the line break.

## Honest limits

- This converts text. It does not fetch data from a spreadsheet
  account, and it cannot see formatting, formulas, or merged cells.
  Pasted values only.
- Alignment detection is a majority vote per column. A column mixing
  numbers and words may align the way the user did not want. The
  `--align` flag settles it.
- Some Markdown renderers do not support `\|` inside tables or `<br>`
  in cells. GitHub, GitLab, and most wiki tools do. If the target is
  strict CommonMark with no table extension, tables will not render
  at all, and no converter can fix that.
- Very wide data stays wide. The skill warns and suggests cuts, but
  a 12-column dataset in Markdown is a compromise whatever you do.

## Troubleshooting

- **The table renders as plain text.** The header separator row is
  missing or malformed, or the renderer has no table support. Check
  that line two is dashes and pipes, and that there is a blank line
  before the table.
- **A row has an extra column.** A cell contains an unescaped pipe.
  It must be `\|`. Re-run the conversion rather than patching by hand.
- **Numbers align left.** The column has enough non-numeric cells to
  lose the majority vote, often units like `12 kg`. Use `--align` to
  force it, or move the unit into the header.
- **The paste collapsed into one column.** The spreadsheet copy lost
  its tabs, usually through a chat window. Ask for the CSV export
  instead.
- **Accented characters look broken in the CSV round trip.** The file
  was probably saved in a legacy encoding. Re-export as UTF-8.
