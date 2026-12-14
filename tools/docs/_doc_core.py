"""文档版本比较工具的公共命令行。"""
import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import unquote, urlsplit


def change(before, after):
    return [(key, before[key], after[key]) for key in sorted(before.keys() & after.keys())
            if before[key] != after[key]]


def unique(rows):
    counts = Counter(key for key, _ in rows)
    return {key: value for key, value in rows if counts[key] == 1}


def mdlines(text):
    fence = None
    for line in text.splitlines():
        match = re.match(r"^ {0,3}(\x60{3,}|~{3,})(.*)$", line)
        if fence:
            if match and match[1][0] == fence[0] and len(match[1]) >= len(fence) and not match[2].strip():
                fence = None
            yield ""
        elif match:
            fence = match[1]
            yield ""
        else:
            yield line


def visible(text):
    return "\n".join(mdlines(text))


def atx_sections(text):
    lines = list(mdlines(text))
    headings = []
    for i, line in enumerate(lines):
        m = re.fullmatch(r" {0,3}(#{1,6})[ \t]+(.+?)[ \t]*#*[ \t]*", line)
        if m:
            slug = re.sub(r"[^\w -]", "", m[2].lower()).replace(" ", "-")
            if slug:
                headings.append((i, slug))
    occupied = set()
    data = {}
    for k, (i, slug) in enumerate(headings):
        assigned = slug
        number = 0
        while assigned in occupied:
            number += 1
            assigned = f"{slug}-{number}"
        occupied.add(assigned)
        end = headings[k + 1][0] if k + 1 < len(headings) else len(lines)
        data[assigned] = (slug, "\n".join(lines[i + 1:end]).strip())
    return data


def local_paths(root, doc, text, images=False):
    start = "!" if images else "(?<!!)"
    found = {}
    for m in re.finditer(start + r"\[([^\]\n]+)\]\(([^)\s]+)\)", visible(text)):
        try:
            url = urlsplit(m[2])
            if url.scheme or url.netloc or url.path.startswith("/"):
                continue
            dest = ((root / doc).parent / unquote(url.path or Path(doc).name)).resolve()
            rel = dest.relative_to(root.resolve()).as_posix()
        except ValueError:
            continue
        found[(m[1], m[2])] = (rel, unquote(url.fragment))
    return found


def link_retarget(oldroot, newroot, olddoc, newdoc, a, b):
    x, y = local_paths(oldroot, olddoc, a), local_paths(newroot, newdoc, b)
    rows = []
    for label, p in x.keys() & y.keys():
        f1, slug = x[label, p]
        f2, other = y[label, p]
        if not slug or slug != other or f1 != f2:
            continue
        q1, q2 = oldroot / f1, newroot / f2
        if not q1.is_file() or not q2.is_file() or q1.suffix.lower() != ".md":
            continue
        left, right = atx_sections(q1.read_text(encoding="utf-8")), atx_sections(q2.read_text(encoding="utf-8"))
        if slug in left and slug in right and left[slug] != right[slug]:
            name, body = left[slug]
            if name != right[slug][0] or not body:
                continue
            matches = [key for key, val in right.items() if val == left[slug]]
            if len(matches) == 1 and matches[0] != slug:
                rows.append((f"{label}: {p}", slug, matches[0]))
    return sorted(rows)


def relocated_links(oldroot, newroot, olddoc, newdoc, a, b):
    x, y = local_paths(oldroot, olddoc, a), local_paths(newroot, newdoc, b)
    return sorted((f"{key[0]}: {key[1]}", x[key][0], y[key][0])
                  for key in x.keys() & y.keys()
                  if x[key][0] != y[key][0]
                  and (oldroot / x[key][0]).is_file() and (newroot / y[key][0]).is_file())


def definitions(text, pattern):
    result = {}
    for m in re.finditer(pattern, visible(text), re.M):
        result.setdefault(" ".join(m[1].lower().split()), m[2].strip())
    return result


def used_def(a, b, pattern, use):
    def collect(text):
        plain = visible(text)
        defs = definitions(text, pattern)
        body = re.sub(pattern, "", plain, flags=re.M)
        refs = {" ".join(m[1].lower().split()) for m in re.finditer(use, body, re.M)}
        return {key: val for key, val in defs.items() if key in refs}
    return change(collect(a), collect(b))


def ref_target(a, b):
    return used_def(a, b, r"^ {0,3}\[([^\]^\n]+)\]:[ \t]*(<[^>\n]+>|[^\s]+)",
                    r"\[[^\]\n]+\]\[([^\]\n]+)\]")


def fenced_language(a, b):
    def collect(text):
        lines = text.splitlines()
        i = 0
        rows = []
        while i < len(lines):
            m = re.match(r"^ {0,3}(\x60{3,}|~{3,})[ \t]*([^ \t]*)", lines[i])
            if not m:
                i += 1
                continue
            end = i + 1
            closer = r"^ {0,3}" + re.escape(m[1][0]) + "{" + str(len(m[1])) + r",}[ \t]*$"
            while end < len(lines) and not re.fullmatch(closer, lines[end]):
                end += 1
            if i + 1 < end < len(lines):
                rows.append(("\n".join(lines[i+1:end]), m[2]))
            i = end + 1
        return unique(rows)
    return change(collect(a), collect(b))


def task_reset(a, b):
    p = r"^ {0,3}[-*+] \[([xX ])\] +(.+)$"
    def collect(s):
        return unique([(m[2].strip(), m[1].lower()) for m in re.finditer(p, visible(s), re.M)])
    return [(k, x, y) for k, x, y in change(collect(a), collect(b)) if x == "x" and y == " "]


def parsed_tables(text):
    lines = list(mdlines(text))
    for i in range(len(lines) - 2):
        if not lines[i].startswith("|") or not re.fullmatch(r"\|(?:[ \t]*:?-{3,}:?[ \t]*\|)+", lines[i+1]):
            continue
        def cells(line):
            return tuple(part.strip() for part in line.strip().strip("|").split("|"))
        header = cells(lines[i])
        if len(set(header)) != len(header):
            continue
        rows = []
        j = i + 2
        while j < len(lines) and re.fullmatch(r"\|[^\\\n]*\|", lines[j]):
            row = cells(lines[j])
            if len(row) != len(header):
                break
            rows.append(row)
            j += 1
        if rows:
            yield header, rows


def table_columns(a, b):
    def collect(s):
        return unique([(" | ".join(sorted(header)), (header, rows)) for header, rows in parsed_tables(s)])
    return [(label, x[0], y[0]) for label, x, y in change(collect(a), collect(b))
            if x[0] != y[0] and x[1] == y[1] and any(len(set(row)) > 1 for row in x[1])]


def abbreviation(a, b):
    return used_def(a, b, r"^\*\[([^\]\n]+)\]:[ \t]*(.+)$", r"\b([A-Z][A-Z0-9]{1,})\b")


def image_state(oldroot, newroot, olddoc, newdoc, a, b, measure):
    def collect(root, doc, s):
        rows = {}
        for key, (rel, frag) in local_paths(root, doc, s, images=True).items():
            p = root / rel
            if p.is_file() and not frag:
                data = measure(p)
                if data is not None:
                    rows[" : ".join(key)] = data
        return rows
    return change(collect(oldroot, olddoc, a), collect(newroot, newdoc, b))


def image_bytes(*args):
    import hashlib
    def digest(path):
        with path.open("rb") as f:
            sha = hashlib.sha256()
            for block in iter(lambda: f.read(131072), b""):
                sha.update(block)
        return sha.hexdigest()
    return image_state(*args, digest)


def png_shape(*args):
    import struct
    def size(path):
        with path.open("rb") as f:
            raw = f.read(24)
        if len(raw) == 24 and raw[:16] == b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR":
            return struct.unpack(">II", raw[16:])
        return None
    return image_state(*args, size)


def include_tags(oldroot, newroot, olddoc, newdoc, a, b):
    def collect(root, doc, text):
        result = {}
        for m in re.finditer(r"^include::([^{}\[\]\n]+)\[tag=([\w-]+)\]$", text, re.M):
            p = ((root / doc).parent / m[1]).resolve()
            if not p.is_relative_to(root.resolve()) or not p.is_file():
                continue
            tag = re.escape(m[2])
            match = re.findall(r"^[^\n]*\btag::" + tag + r"\[\][^\n]*\n(.*?)^[^\n]*\bend::" +
                               tag + r"\[\]", p.read_text(encoding="utf-8"), re.M | re.S)
            if len(match) == 1:
                result[m[0]] = match[0]
        return result
    return change(collect(oldroot, olddoc, a), collect(newroot, newdoc, b))


def rst_target(a, b):
    def collect(s):
        p = r"^\.\. _([\w -]+):[ \t]*((?:https?://)[^\s]+)$"
        defs = definitions(s, p)
        body = re.sub(p, "", s, flags=re.M)
        refs = {m.lower() for m in re.findall(r"(?<![\w_])([A-Za-z][\w-]*)_(?![\w_])", body)}
        refs.update(m.lower() for m in re.findall(r"\x60([\w -]+)\x60_(?!_)", body))
        return {key: val for key, val in defs.items() if key in refs}
    return change(collect(a), collect(b))


def footnote(a, b):
    return used_def(a, b, r"^ {0,3}\[\^([^\]\n]+)\]:[ \t]*(.+)$", r"\[\^([^\]\n]+)\]")


def sample_marker(oldroot, newroot, olddoc, newdoc, a, b):
    import hashlib
    def collect(root, doc, s):
        rows = {}
        pattern = r"^<!-- sample-from: ([^\n;]+); sha256: ([a-f0-9]{64}) -->$"
        for m in re.finditer(pattern, visible(s), re.M):
            p = ((root / doc).parent / m[1]).resolve()
            if p.is_relative_to(root.resolve()) and p.is_file():
                rows[m[0]] = hashlib.sha256(p.read_bytes()).hexdigest() == m[2]
        return rows
    return [(key, x, y) for key, x, y in change(collect(oldroot, olddoc, a),
                                                collect(newroot, newdoc, b)) if x and not y]


def duplicate_row_swap(a, b):
    def collect(s):
        rows = []
        for header, table in parsed_tables(s):
            freqs = Counter(row[0] for row in table)
            for key, number in freqs.items():
                if number > 1:
                    rows.append((" | ".join(header) + " : " + key,
                                 tuple(row for row in table if row[0] == key)))
        return unique(rows)
    return [(key, left, right) for key, left, right in change(collect(a), collect(b))
            if Counter(left) == Counter(right)]


def ordinal_drift(a, b):
    def collect(s):
        p = r"<!-- 步骤: ([\w-]+) -->\n((?:[0-9]+\. .+\n?)+)"
        rows = {}
        for m in re.finditer(p, visible(s), re.M):
            block = [re.fullmatch(r"([0-9]+)\. (.+)", line) for line in m[2].splitlines()]
            if not block or not all(block):
                continue
            refs = {int(q) for q in re.findall(r"步骤 " + re.escape(m[1]) + r"#([0-9]+)", s)}
            start = int(block[0][1])
            for i, row in enumerate(block, start):
                if i in refs:
                    rows[m[1] + "#" + str(i)] = row[2]
        return rows
    return change(collect(a), collect(b))


def quote_attribution(a, b):
    def collect(s):
        matches = re.finditer(r"^((?:> (?!— ).+\n)+)> — ([^\n]+)$", visible(s), re.M)
        return unique([(m[1].strip(), m[2].strip()) for m in matches])
    return change(collect(a), collect(b))


def alert_kind(a, b):
    def collect(s):
        matches = re.finditer(r"^> \[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\n((?:> .*?(?:\n|$))+)",
                              visible(s), re.M)
        return unique([(m[2].strip(), m[1]) for m in matches])
    return change(collect(a), collect(b))


def details_default(a, b):
    def collect(s):
        matches = re.finditer(r"^<details( open(?:=\"open\")?)?>[ \t]*\n<summary>([^<\n]+)</summary>",
                              visible(s), re.M)
        return unique([(m[2].strip(), bool(m[1])) for m in matches])
    return change(collect(a), collect(b))


def in_root(root, name):
    path = (root / name).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError("文档路径不得离开版本目录")
    return path


def run(check, description, tree=False):
    p = argparse.ArgumentParser(description=description)
    if tree:
        p.add_argument("旧目录", type=Path)
        p.add_argument("新目录", type=Path)
        p.add_argument("旧文档", help="相对于旧目录的路径")
        p.add_argument("新文档", nargs="?", help="缺省时沿用旧文档路径")
    else:
        p.add_argument("旧文档", type=Path)
        p.add_argument("新文档", type=Path)
    a = vars(p.parse_args())
    try:
        if tree:
            r1, r2, n1 = (a[k] for k in ("旧目录", "新目录", "旧文档"))
            n2 = a["新文档"] or n1
            result = check(r1, r2, n1, n2, in_root(r1, n1).read_text(encoding="utf-8"),
                           in_root(r2, n2).read_text(encoding="utf-8"))
        else:
            result = check(a["旧文档"].read_text(encoding="utf-8"),
                           a["新文档"].read_text(encoding="utf-8"))
    except (ValueError, OSError) as exc:
        p.exit(2, f"读取失败：{exc}\n")
    print(json.dumps([{"项": k, "旧": x, "新": y} for k, x, y in result], ensure_ascii=False, indent=2))
    return 1 if result else 0

