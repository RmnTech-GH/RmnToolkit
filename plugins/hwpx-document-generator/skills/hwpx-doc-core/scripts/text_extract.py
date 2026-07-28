#!/usr/bin/env python3
"""Extract text from an HWPX document.

Wraps python-hwpx's TextExtractor for convenient CLI use.

Usage:
    python text_extract.py document.hwpx
    python text_extract.py document.hwpx --format markdown
    python text_extract.py document.hwpx --include-tables
"""

import argparse
import sys
from pathlib import Path

from hwpx import TextExtractor

_HP = "{http://www.hancom.co.kr/hwpml/2011/paragraph}"


def extract_plain(hwpx_path: str, *, include_tables: bool = False) -> str:
    """Extract plain text from HWPX file."""

    object_behavior = "nested" if include_tables else "skip"
    with TextExtractor(hwpx_path) as ext:
        return ext.extract_text(
            include_nested=include_tables,
            object_behavior=object_behavior,
            skip_empty=True,
        )


def _cell_paragraphs(tc, extractor) -> list[str]:
    """Extract text paragraphs directly inside a table cell."""
    parts: list[str] = []
    for sub in tc.findall(f"{_HP}subList"):
        for p in sub.findall(f"{_HP}p"):
            t = extractor.paragraph_text(p, object_behavior="skip").strip()
            if t:
                parts.append(t)
    return parts


def _render_table(tbl, extractor, lines: list[str]) -> None:
    """Render a <hp:tbl> element as a Markdown table using cellAddr/cellSpan."""
    col_cnt = int(tbl.get("colCnt", 0))
    row_cnt = int(tbl.get("rowCnt", 0))
    if not col_cnt or not row_cnt:
        return

    # Build grid using actual cell addresses from the XML
    grid = [["" for _ in range(col_cnt)] for _ in range(row_cnt)]
    raw_paras: dict[tuple[int, int], list[str]] = {}

    for tr in tbl.findall(f"{_HP}tr"):
        for tc in tr.findall(f"{_HP}tc"):
            addr = tc.find(f"{_HP}cellAddr")
            if addr is None:
                continue
            r = int(addr.get("rowAddr", 0))
            c = int(addr.get("colAddr", 0))
            if r < row_cnt and c < col_cnt:
                paras = _cell_paragraphs(tc, extractor)
                grid[r][c] = " <br> ".join(paras)
                raw_paras[(r, c)] = paras

    # Single-cell table = text box (common in Korean documents)
    # Output as separate lines instead of a single <br>-joined line
    if col_cnt == 1 and row_cnt == 1:
        for p in raw_paras.get((0, 0), []):
            lines.append(p)
        return

    # Drop columns that are empty in every row (artifacts of merged cells)
    non_empty_cols = [
        c for c in range(col_cnt)
        if any(grid[r][c] for r in range(row_cnt))
    ]
    if not non_empty_cols:
        return
    grid = [[grid[r][c] for c in non_empty_cols] for r in range(row_cnt)]
    actual_cols = len(non_empty_cols)

    # Column widths for alignment
    widths = [
        max(max((len(grid[r][c]) for r in range(row_cnt)), default=0), 3)
        for c in range(actual_cols)
    ]

    def fmt(row_data: list[str]) -> str:
        return "| " + " | ".join(
            row_data[c].ljust(widths[c]) for c in range(actual_cols)
        ) + " |"

    lines.append("")
    lines.append(fmt(grid[0]))
    lines.append("| " + " | ".join("-" * w for w in widths) + " |")
    for r in range(1, row_cnt):
        lines.append(fmt(grid[r]))
    lines.append("")


def extract_markdown(hwpx_path: str) -> str:
    """Extract text as Markdown with tables preserved (cellAddr/cellSpan aware)."""

    lines: list[str] = []

    with TextExtractor(hwpx_path) as ext:
        for section in ext.iter_sections():
            if lines:
                lines.append("")
                lines.append("---")
                lines.append("")

            for para in ext.iter_paragraphs(section, include_nested=False):
                tables = para.element.findall(f".//{_HP}tbl")

                if tables:
                    # Text before/around the table in the same paragraph
                    text = para.text(object_behavior="skip").strip()
                    if text:
                        lines.append(text)
                    for tbl in tables:
                        _render_table(tbl, ext, lines)
                else:
                    text = para.text(object_behavior="skip").strip()
                    if text:
                        lines.append(text)

    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract text from an HWPX document")
    parser.add_argument("input", help="Path to .hwpx file")
    parser.add_argument(
        "--format",
        "-f",
        choices=["plain", "markdown"],
        default="plain",
        help="Output format (default: plain)",
    )
    parser.add_argument(
        "--include-tables",
        action="store_true",
        help="Include text from tables and nested objects (plain mode)",
    )
    parser.add_argument(
        "--output",
        "-o",
        help="Output file path (default: stdout)",
    )
    args = parser.parse_args()

    if not Path(args.input).is_file():
        print(f"Error: File not found: {args.input}", file=sys.stderr)
        sys.exit(1)

    if args.format == "markdown":
        result = extract_markdown(args.input)
    else:
        result = extract_plain(args.input, include_tables=args.include_tables)

    if args.output:
        Path(args.output).write_text(result, encoding="utf-8")
        print(f"Extracted to: {args.output}", file=sys.stderr)
    else:
        print(result)


if __name__ == "__main__":
    main()
