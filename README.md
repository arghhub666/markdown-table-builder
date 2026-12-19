# Markdown Table Builder

Free AI-agent skill: turn CSV, TSV, or rows pasted from a spreadsheet
into a clean Markdown table, and turn a Markdown table back into CSV.

Get it on Agensi: https://agensi.io/skills/markdown-table-builder

## What it does

- Converts CSV, TSV, and pasted spreadsheet rows to Markdown
- Right-aligns numeric columns so figures line up
- Escapes pipe characters inside cells so rows do not split
- Keeps line breaks inside cells as `<br>`, restores them in CSV
- Converts a Markdown table back to CSV
- Warns when a table is too wide to read comfortably

## Example

Input:

```
Item,Qty,Price,Note
"Coffee, ground 250g",12,8.50,"Restock | weekly"
```

Output:

```
| Item                | Qty | Price | Note              |
| ------------------- | --: | ----: | ----------------- |
| Coffee, ground 250g |  12 |  8.50 | Restock \| weekly |
```

The skill includes a small Python script (standard library only) so
the conversion is exact, with a real CSV parser instead of splitting
on commas.

## Limits

It converts pasted values, so spreadsheet formatting, formulas, and
merged cells do not carry over. Escaped pipes and `<br>` in cells
work on GitHub, GitLab, and most wiki tools.
