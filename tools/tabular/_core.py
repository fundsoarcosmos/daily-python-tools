"""用于小型导出交接审计，不修改输入。"""
import argparse
from decimal import DecimalException
import csv
import json
import sys


def load(path, key=None):
    with open(path, newline="", encoding="utf-8-sig") as f:
        it = csv.reader(f, delimiter="\t" if path.lower().endswith(".tsv") else ",", strict=True)
        header = next(it, [])
        if not header or any(not x for x in header) or len(set(header)) != len(header):
            raise ValueError(f"{path}：表头不能为空或重复")
        rows = []
        for row in it:
            if not row:
                continue
            if len(row) != len(header):
                raise ValueError(f"{path}：截至第 {it.line_num} 行，字段数与表头不一致")
            rows.append(dict(zip(header, row)))
    if key is None:
        return rows
    if key not in header:
        raise ValueError(f"{path}：缺少键列 {key}")
    indexed = {}
    for row in rows:
        value = row[key]
        if not value or value in indexed:
            raise ValueError(f"{path}：键为空或重复")
        indexed[value] = row
    return indexed


def run(description, fn, flags=(), keyed=True):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("before", help="旧导出 CSV/TSV")
    parser.add_argument("after", help="新导出 CSV/TSV")
    if keyed:
        parser.add_argument("key", help="唯一键列名")
    for dest, help_text in flags:
        parser.add_argument(dest, help=help_text)
    args = vars(parser.parse_args())
    try:
        key = args.pop("key", None)
        result = fn(load(args.pop("before"), key), load(args.pop("after"), key), **args)
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    except (ValueError, OSError, csv.Error, KeyError, DecimalException) as e:
        parser.exit(2, f"输入错误：{e}\n")
