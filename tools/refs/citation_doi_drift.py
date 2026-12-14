"""检查正文中未改动的引用段落是否因书目更新而指向不同 DOI。"""
from argparse import ArgumentParser
from collections import defaultdict
import json
from pathlib import Path
import re


def read_json(path):
    return Path(path).read_text(encoding="utf-8-sig")


def entries(raw):
    if not isinstance(raw, list):
        raise ValueError("CSL JSON 必须为数组")
    result = {}
    for record in raw:
        if not isinstance(record, dict) or not isinstance(record.get("id"), (str, int)):
            raise ValueError("每条书目必须有 id")
        key = str(record["id"])
        if key in result:
            raise ValueError(f"书目编号重复：{key}")
        doi = record.get("DOI")
        normalized = re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", "", doi.strip(), flags=re.I).casefold() if isinstance(doi, str) else ""
        result[key] = normalized if re.fullmatch(r"10\.\d{4,9}/\S+", normalized) else ""
    return result


def citation_keys(node):
    if isinstance(node, dict):
        if node.get("t") == "Cite":
            for citation in node["c"][0]:
                key = citation.get("citationId")
                if isinstance(key, str):
                    yield key
        for value in node.values():
            yield from citation_keys(value)
    elif isinstance(node, list):
        for value in node:
            yield from citation_keys(value)


def blocks(raw):
    if not isinstance(raw, dict) or not isinstance(raw.get("blocks"), list):
        raise ValueError("Pandoc JSON 缺少 blocks 数组")
    grouped = defaultdict(list)
    for pos, block in enumerate(raw["blocks"], 1):
        if not isinstance(block, dict):
            raise ValueError("Pandoc 正文块必须为对象")
        if block.get("t") in {"Para", "Plain"}:
            keys = sorted(set(citation_keys(block)))
            if keys:
                signature = json.dumps(block, sort_keys=True, ensure_ascii=False)
                grouped[signature].append((pos, keys))
    return grouped


def compare(old_doc, new_doc, old_refs, new_refs):
    old, new = blocks(old_doc), blocks(new_doc)
    old_dois, new_dois = entries(old_refs), entries(new_refs)
    findings = []
    for signature, positions in new.items():
        # 完全相同的重复段落仍无法唯一配对，所以不猜测。
        if len(positions) != 1 or len(old.get(signature, [])) != 1:
            continue
        new_pos, keys = positions[0]
        for key in keys:
            before, after = old_dois.get(key), new_dois.get(key)
            if before and after and before != after:
                findings.append({"引用键": key, "旧块号": old[signature][0][0],
                                 "新块号": new_pos, "旧DOI": before, "新DOI": after})
    return findings


def main():
    parser = ArgumentParser(description=__doc__)
    for arg, help_text in (
        ("old_document", "旧版 Pandoc JSON 正文"), ("new_document", "新版 Pandoc JSON 正文"),
        ("old_bibliography", "旧版 CSL JSON 书目"), ("new_bibliography", "新版 CSL JSON 书目")
    ):
        parser.add_argument(arg, help=help_text)
    args = parser.parse_args()
    try:
        findings = compare(*(json.loads(read_json(path)) for path in vars(args).values()))
    except (OSError, ValueError, TypeError, KeyError, IndexError, RecursionError) as exc:
        parser.exit(2, f"输入错误：{exc}\n")
    print(json.dumps(findings, ensure_ascii=False, indent=2))
    return int(bool(findings))


if __name__ == "__main__":
    raise SystemExit(main())
