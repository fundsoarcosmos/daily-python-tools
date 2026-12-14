"""统计 CSV 指定列中每个值出现的次数，仅使用 Python 标准库。"""
import argparse
import csv
import sys
from collections import Counter


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", help="UTF-8 CSV 文件路径")
    parser.add_argument("column", help="完整列名")
    args = parser.parse_args()
    try:
        with open(args.file, encoding="utf-8-sig", newline="") as source:
            reader = csv.reader(source, strict=True)
            header = next(reader, [])
            if header.count(args.column) != 1:
                raise ValueError(f"列名 {args.column!r} 必须恰好出现一次")
            index = header.index(args.column)
            counts = Counter()
            for row in reader:
                if not row:
                    continue
                if len(row) != len(header):
                    raise ValueError(f"截至第 {reader.line_num} 行的记录列数不正确")
                counts[row[index]] += 1
    except (OSError, UnicodeError, csv.Error, ValueError) as error:
        parser.exit(2, f"{parser.prog}: {error}\n")
    writer = csv.writer(sys.stdout, lineterminator="\r\n")
    writer.writerow(["值", "次数"])
    writer.writerows(sorted(counts.items(), key=lambda item: (-item[1], item[0])))


if __name__ == "__main__":
    main()
