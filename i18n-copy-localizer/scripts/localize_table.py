#!/usr/bin/env python3
"""Inspect, extract, and apply i18n spreadsheet translations.

The script never translates text by itself. It helps an agent preserve the
original table while adding or filling one target-language column.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from copy import copy
from pathlib import Path
from typing import Any


KEY_CANDIDATES = {
    "id",
    "key",
    "i18nkey",
    "i18n_key",
    "langkey",
    "languagekey",
    "stringid",
    "messageid",
    "resourceid",
    "multilingualkey",
    "translationkey",
    "resourcekey",
    "多语言key",
    "多语言键",
    "国际化key",
    "文案key",
    "资源key",
    "键",
}

SOURCE_CANDIDATES = {
    "zh",
    "zhcn",
    "zh-cn",
    "chinese",
    "source",
    "sourcecopy",
    "中文",
    "简体中文",
    "中文内容",
    "中文文案",
    "中文名称",
    "中文描述",
    "文案",
    "内容",
    "原文",
}

CONTEXT_HINTS = (
    "context",
    "scene",
    "screen",
    "view",
    "where",
    "page",
    "location",
    "usage",
    "feature",
    "module",
    "comment",
    "note",
    "页面",
    "位置",
    "场景",
    "功能",
    "模块",
    "说明",
    "备注",
    "描述",
)

TYPE_HINTS = (
    "type",
    "copytype",
    "category",
    "文案类型",
    "类型",
    "组件",
)


def die(message: str) -> None:
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(2)


def normalize_header(value: Any) -> str:
    text = "" if value is None else str(value)
    return "".join(ch for ch in text.strip().lower() if ch not in " _-/:：()（）[]【】")


def contains_chinese(value: Any) -> bool:
    text = "" if value is None else str(value)
    return any("\u4e00" <= char <= "\u9fff" for char in text)


def load_openpyxl():
    try:
        import openpyxl  # type: ignore
    except ImportError as exc:
        die(
            "openpyxl is required for .xlsx files. Use the Codex bundled Python "
            "runtime or install openpyxl in the current Python environment."
        )
    return openpyxl


def read_csv(path: Path) -> tuple[list[str], list[dict[str, Any]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        headers = list(reader.fieldnames or [])
        rows = [dict(row) for row in reader]
    if not headers:
        die("CSV has no header row")
    return headers, rows


def write_csv(path: Path, headers: list[str], rows: list[dict[str, Any]]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)


def workbook_and_sheet(path: Path, sheet_name: str | None):
    openpyxl = load_openpyxl()
    workbook = openpyxl.load_workbook(path)
    if sheet_name:
        if sheet_name not in workbook.sheetnames:
            die(f"sheet not found: {sheet_name}")
        sheet = workbook[sheet_name]
    else:
        sheet = workbook.active
    return workbook, sheet


def xlsx_headers(sheet, header_row: int) -> list[str]:
    headers = []
    for cell in sheet[header_row]:
        headers.append("" if cell.value is None else str(cell.value).strip())
    while headers and headers[-1] == "":
        headers.pop()
    if not headers:
        die("worksheet has no header row")
    return headers


def find_column(
    headers: list[str],
    explicit: str | None,
    candidates: set[str] | None = None,
    hints: tuple[str, ...] = (),
) -> str | None:
    if explicit:
        if explicit in headers:
            return explicit
        normalized = normalize_header(explicit)
        for header in headers:
            if normalize_header(header) == normalized:
                return header
        die(f"column not found: {explicit}")

    for header in headers:
        normalized = normalize_header(header)
        if candidates and normalized in {normalize_header(item) for item in candidates}:
            return header

    for header in headers:
        normalized = normalize_header(header)
        if any(normalize_header(hint) in normalized for hint in hints):
            return header
    return None


def infer_context_columns(headers: list[str], key_col: str | None, source_col: str, target_col: str) -> list[str]:
    result = []
    excluded = {key_col, source_col, target_col}
    for header in headers:
        if header in excluded:
            continue
        normalized = normalize_header(header)
        if any(normalize_header(hint) in normalized for hint in CONTEXT_HINTS + TYPE_HINTS):
            result.append(header)
    return result


def infer_source_column_by_content(headers: list[str], rows: list[dict[str, Any]]) -> str | None:
    scores: dict[str, int] = {header: 0 for header in headers}
    for row in rows:
        for header in headers:
            if contains_chinese(row.get(header)):
                scores[header] += 1
    best_header = None
    best_score = 0
    for header, score in scores.items():
        if score > best_score:
            best_header = header
            best_score = score
    return best_header if best_score > 0 else None


def split_columns(value: str | None) -> list[str]:
    if not value:
        return []
    return [item.strip() for item in value.split(",") if item.strip()]


def inspect(args: argparse.Namespace) -> None:
    path = Path(args.input)
    if path.suffix.lower() == ".csv":
        headers, rows = read_csv(path)
        print(json.dumps({"file": str(path), "format": "csv", "headers": headers, "rows": len(rows)}, ensure_ascii=False, indent=2))
        return

    workbook, sheet = workbook_and_sheet(path, args.sheet)
    headers = xlsx_headers(sheet, args.header_row)
    payload = {
        "file": str(path),
        "format": "xlsx",
        "sheets": workbook.sheetnames,
        "active_sheet": sheet.title,
        "headers": headers,
        "max_row": sheet.max_row,
        "max_column": sheet.max_column,
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))


def build_worklist_from_rows(
    headers: list[str],
    rows: list[dict[str, Any]],
    row_offset: int,
    args: argparse.Namespace,
) -> dict[str, Any]:
    key_col = find_column(headers, args.key_column, KEY_CANDIDATES)
    source_col = find_column(headers, args.source_column, SOURCE_CANDIDATES) or infer_source_column_by_content(headers, rows)
    if not source_col:
        die(f"could not infer Chinese source column. Headers: {headers}")

    context_columns = split_columns(args.context_columns) or infer_context_columns(headers, key_col, source_col, args.target_column)
    missing = [column for column in context_columns if column not in headers]
    if missing:
        die(f"context column(s) not found: {missing}")

    type_col = find_column(headers, args.type_column, hints=TYPE_HINTS)
    work_rows = []
    for index, row in enumerate(rows, start=row_offset):
        source = row.get(source_col)
        source_text = "" if source is None else str(source).strip()
        if not source_text:
            continue
        work_rows.append(
            {
                "row_index": index,
                "key": row.get(key_col, "") if key_col else "",
                "source": source_text,
                "copy_type": row.get(type_col, "") if type_col else "",
                "context": {column: row.get(column, "") for column in context_columns},
                "existing_target": row.get(args.target_column, "") if args.target_column in headers else "",
            }
        )

    return {
        "metadata": {
            "key_column": key_col,
            "source_column": source_col,
            "target_column": args.target_column,
            "context_columns": context_columns,
            "type_column": type_col,
            "row_count": len(work_rows),
        },
        "rows": work_rows,
    }


def extract(args: argparse.Namespace) -> None:
    path = Path(args.input)
    if path.suffix.lower() == ".csv":
        headers, rows = read_csv(path)
        payload = build_worklist_from_rows(headers, rows, 2, args)
    else:
        _workbook, sheet = workbook_and_sheet(path, args.sheet)
        headers = xlsx_headers(sheet, args.header_row)
        rows = []
        for row_values in sheet.iter_rows(min_row=args.header_row + 1, max_col=len(headers), values_only=True):
            rows.append({headers[index]: row_values[index] for index in range(len(headers))})
        payload = build_worklist_from_rows(headers, rows, args.header_row + 1, args)
        payload["metadata"]["sheet"] = sheet.title
        payload["metadata"]["header_row"] = args.header_row

    output = Path(args.output)
    output.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {payload['metadata']['row_count']} rows to {output}")


def load_translations(path: Path, target_column: str) -> dict[tuple[str, str], str]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, list):
        items = data
    else:
        items = data.get("translations", data.get("rows", []))
    translations: dict[tuple[str, str], str] = {}
    for item in items:
        if not isinstance(item, dict):
            continue
        row_index = str(item.get("row_index", "")).strip()
        key = str(item.get("key", "")).strip()
        value = item.get(target_column, item.get("translation", item.get("target", item.get("text", ""))))
        value_text = "" if value is None else str(value)
        if row_index:
            translations[("row", row_index)] = value_text
        if key:
            translations[("key", key)] = value_text
    return translations


def copy_cell_format(source_cell, target_cell) -> None:
    if source_cell.has_style:
        target_cell._style = copy(source_cell._style)
    if source_cell.number_format:
        target_cell.number_format = source_cell.number_format
    if source_cell.alignment:
        target_cell.alignment = copy(source_cell.alignment)
    if source_cell.font:
        target_cell.font = copy(source_cell.font)
    if source_cell.fill:
        target_cell.fill = copy(source_cell.fill)
    if source_cell.border:
        target_cell.border = copy(source_cell.border)


def apply_to_csv(args: argparse.Namespace) -> None:
    headers, rows = read_csv(Path(args.input))
    key_col = find_column(headers, args.key_column, KEY_CANDIDATES)
    if args.target_column not in headers:
        headers.append(args.target_column)
    translations = load_translations(Path(args.translations), args.target_column)
    changed = 0
    for index, row in enumerate(rows, start=2):
        value = translations.get(("row", str(index)))
        if value is None and key_col:
            value = translations.get(("key", str(row.get(key_col, "")).strip()))
        if value is not None:
            row[args.target_column] = value
            changed += 1
    write_csv(Path(args.output), headers, rows)
    print(f"wrote {changed} translations to {args.output}")


def apply_to_xlsx(args: argparse.Namespace) -> None:
    workbook, sheet = workbook_and_sheet(Path(args.input), args.sheet)
    headers = xlsx_headers(sheet, args.header_row)
    key_col = find_column(headers, args.key_column, KEY_CANDIDATES)
    key_idx = headers.index(key_col) + 1 if key_col else None

    if args.target_column in headers:
        target_idx = headers.index(args.target_column) + 1
    else:
        target_idx = len(headers) + 1
        header_cell = sheet.cell(row=args.header_row, column=target_idx, value=args.target_column)
        if target_idx > 1:
            copy_cell_format(sheet.cell(row=args.header_row, column=target_idx - 1), header_cell)

    translations = load_translations(Path(args.translations), args.target_column)
    changed = 0
    for row_index in range(args.header_row + 1, sheet.max_row + 1):
        value = translations.get(("row", str(row_index)))
        if value is None and key_idx:
            key = str(sheet.cell(row=row_index, column=key_idx).value or "").strip()
            value = translations.get(("key", key))
        if value is None:
            continue
        cell = sheet.cell(row=row_index, column=target_idx, value=value)
        if target_idx > 1:
            copy_cell_format(sheet.cell(row=row_index, column=target_idx - 1), cell)
        changed += 1

    workbook.save(args.output)
    print(f"wrote {changed} translations to {args.output}")


def apply(args: argparse.Namespace) -> None:
    path = Path(args.input)
    if path.suffix.lower() == ".csv":
        apply_to_csv(args)
    else:
        apply_to_xlsx(args)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    def add_common(subparser: argparse.ArgumentParser) -> None:
        subparser.add_argument("input", help="Input .xlsx or .csv file")
        subparser.add_argument("--sheet", help="Worksheet name for .xlsx files")
        subparser.add_argument("--header-row", type=int, default=1, help="1-based header row for .xlsx files")

    inspect_parser = subparsers.add_parser("inspect", help="Show sheets and headers")
    add_common(inspect_parser)
    inspect_parser.set_defaults(func=inspect)

    extract_parser = subparsers.add_parser("extract", help="Extract rows that need translation to JSON")
    add_common(extract_parser)
    extract_parser.add_argument("--output", required=True, help="Output JSON worklist")
    extract_parser.add_argument("--key-column", help="Column containing the multilingual key")
    extract_parser.add_argument("--source-column", help="Column containing Chinese source copy")
    extract_parser.add_argument("--target-column", default="en", help="Target language column to add or fill")
    extract_parser.add_argument("--context-columns", help="Comma-separated context columns")
    extract_parser.add_argument("--type-column", help="Copy type column")
    extract_parser.set_defaults(func=extract)

    apply_parser = subparsers.add_parser("apply", help="Apply translated JSON into a target column")
    add_common(apply_parser)
    apply_parser.add_argument("--translations", required=True, help="Translations JSON")
    apply_parser.add_argument("--output", required=True, help="Output .xlsx or .csv file")
    apply_parser.add_argument("--key-column", help="Column containing the multilingual key")
    apply_parser.add_argument("--target-column", default="en", help="Target language column to add or fill")
    apply_parser.set_defaults(func=apply)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
