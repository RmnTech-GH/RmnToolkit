"""Replace text in HWPX and highlight replacements in red.

Usage:
    py -3.13 replace_with_color.py <input.hwpx> <output.hwpx> <search> <replacement> [--limit N]

Example:
    py -3.13 replace_with_color.py template.hwpx out.hwpx "이탈리아 레체" "미국 보스턴"
"""
from __future__ import annotations

import argparse
import copy
import shutil
import sys
from pathlib import Path

from xml.etree import ElementTree as ET

from hwpx import HwpxDocument
from hwpx.document import HwpxOxmlRun, HwpxOxmlParagraph

RED = "#FF0000"


def _iter_all_runs(doc: HwpxDocument):
    """Yield every run in the document, including those inside table cells.

    The built-in ``doc.iter_runs()`` only visits top-level paragraphs and
    misses ``<hp:tbl>/<hp:tr>/<hp:tc>/<hp:p>/<hp:run>`` elements.  This
    helper does a recursive descent through the section XML so that table
    cell content is also covered.
    """
    HP = "{http://www.hancom.co.kr/hwpml/2011/paragraph}"
    for section in doc._root._sections:
        for p_elem in section._element.findall(f".//{HP}p"):
            para = HwpxOxmlParagraph(p_elem, section)
            for run in para.runs:
                yield run


def _make_red_predicate(base_id: str | None):
    """Return a predicate that matches a charPr cloned from *base_id* with red textColor."""
    def predicate(elem) -> bool:
        if elem.get("textColor") != RED:
            return False
        # We tag cloned-red styles with a custom attribute to avoid collisions
        return elem.get("_redBase") == str(base_id)
    return predicate


def _make_red_modifier(elem) -> None:
    """Set textColor to red on a cloned charPr element."""
    elem.set("textColor", RED)


def ensure_red_char_pr(header, base_id: str | None) -> str:
    """Get or create a red-colored charPr based on *base_id*. Returns the new id."""
    # First check if we already created one for this base
    char_props_el = header._char_properties_element(create=False)
    if char_props_el is not None:
        _HH = header._HH if hasattr(header, '_HH') else next(
            (ns for tag, ns in [("{urn:hancom:office:hwpml:2011:paragraph}",
                                  "urn:hancom:office:hwpml:2011:paragraph")]
             if True), ""
        )
        # Search existing red variants we created
        for child in char_props_el:
            if child.get("textColor") == RED and child.get("_redBase") == str(base_id):
                return child.get("id")

    def modifier(elem):
        elem.set("textColor", RED)
        elem.set("_redBase", str(base_id))  # tag for lookup

    new_elem = header.ensure_char_property(
        predicate=_make_red_predicate(base_id),
        modifier=modifier,
        base_char_pr_id=base_id,
    )
    return new_elem.get("id")


def _cleanup_red_base_tags(header) -> None:
    """Remove temporary _redBase attributes before saving."""
    char_props_el = header._char_properties_element(create=False)
    if char_props_el is None:
        return
    for child in char_props_el:
        if "_redBase" in child.attrib:
            del child.attrib["_redBase"]
    header.mark_dirty()


def replace_with_red(
    doc: HwpxDocument,
    search: str,
    replacement: str,
    limit: int | None = None,
    *,
    _header=None,
    _red_id_cache: dict[str | None, str] | None = None,
) -> int:
    """Replace *search* with *replacement*, coloring replaced runs red.

    For batch usage, pass shared *_header* and *_red_id_cache* across calls,
    then call ``cleanup_red_tags(doc)`` once after all replacements.
    """
    header = _header or doc._root.headers[0]
    red_id_cache = _red_id_cache if _red_id_cache is not None else {}
    replacements = 0

    for run in _iter_all_runs(doc):
        if limit is not None and replacements >= limit:
            break

        text = run.text
        if search not in text:
            continue

        # Record original style
        original_id = run.char_pr_id_ref
        remaining = (limit - replacements) if limit is not None else None

        count = run.replace_text(search, replacement, count=remaining)
        if count == 0:
            continue

        # Get or create red variant of this charPr
        cache_key = original_id
        if cache_key not in red_id_cache:
            red_id_cache[cache_key] = ensure_red_char_pr(header, original_id)

        run.char_pr_id_ref = red_id_cache[cache_key]
        replacements += count

        if limit is not None and replacements >= limit:
            break

    # Only auto-cleanup when not in batch mode
    if _header is None:
        _cleanup_red_base_tags(header)
    return replacements


def batch_replace_with_red(
    doc: HwpxDocument,
    pairs: list[tuple[str, str]],
) -> list[tuple[str, str, int]]:
    """Replace multiple search/replacement pairs, all highlighted red.

    Returns a list of (search, replacement, count) tuples.
    """
    header = doc._root.headers[0]
    red_id_cache: dict[str | None, str] = {}
    results = []
    for search, replacement in pairs:
        count = replace_with_red(
            doc, search, replacement,
            _header=header, _red_id_cache=red_id_cache,
        )
        results.append((search, replacement, count))
    _cleanup_red_base_tags(header)
    return results


def main():
    parser = argparse.ArgumentParser(description="Replace text in HWPX with red highlighting")
    parser.add_argument("input", help="Input HWPX file")
    parser.add_argument("output", help="Output HWPX file")
    parser.add_argument("search", help="Text to search for")
    parser.add_argument("replacement", help="Replacement text")
    parser.add_argument("--limit", type=int, default=None, help="Max replacements")
    args = parser.parse_args()

    src = Path(args.input)
    dst = Path(args.output)

    if not src.exists():
        print(f"Error: {src} not found", file=sys.stderr)
        sys.exit(1)

    # Copy source to destination first
    shutil.copy2(src, dst)

    doc = HwpxDocument.open(str(dst))
    count = replace_with_red(doc, args.search, args.replacement, limit=args.limit)
    doc.save_to_path(str(dst))

    print(f"Replaced {count} occurrence(s) of '{args.search}' -> '{args.replacement}' (red)")


if __name__ == "__main__":
    main()
