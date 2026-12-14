"""Check IMP rows in local Markdown timelines and their explicit Detail anchors."""
import re
import sys
from functools import lru_cache
from pathlib import Path

ROW = re.compile(r"\[(IMP-\d{8}-\d+)\]\(([^)#]+)#([^)]+)\)")
HEADING = re.compile(r"^#+\s+(IMP-\d{8}-\d+)\b")
ANCHOR = re.compile(r'<a id="(imp-\d{8}-\d+)"></a>')
STATES = {"进行中", "暂停", "已完成", "已放弃"}


@lru_cache(None)
def targets(path):
    # Only blank lines and other anchors may separate an ID from its heading.
    result = {}
    current = None
    for line in reversed(path.read_text(encoding="utf-8").splitlines()):
        if line.strip() and not line.startswith('<a id="'):
            match = HEADING.match(line)
            current = match[1] if match else None
        if match := ANCHOR.search(line):
            result.setdefault(match[1], []).append(current)
    return result


def check(files):
    seen = {}
    problems = []
    for path in files:
        count = 0
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if not re.match(r"^\|\s*\d{4}-\d{2}-\d{2}\s*\|", line):
                continue
            count += 1
            where = f"{path}:{number}"
            cells = line.split("|", 5)
            row = ROW.fullmatch(cells[2].strip())
            if not row:
                problems.append(f"{where} 改进 ID 或本地链接格式错误")
                continue
            key, file, fragment = row.groups()
            if key in seen:
                problems.append(f"{where} {key} 与 {seen[key]} 重复")
            seen[key] = where
            if len(cells) < 6 or cells[4].strip() not in STATES:
                problems.append(f"{where} {key} 任务状态无效")
            detail = (path.parent / file).resolve()
            if not detail.is_file():
                problems.append(f"{where} 缺少 {file}")
            elif fragment != key.lower() or targets(detail).get(fragment) != [key]:
                problems.append(f"{where} {key} 锚点缺失、重复或指向其他 IMP")
        if not count:
            problems.append(f"{path} 未找到日期开头的索引行")
    print(f"{len(seen)} 个 IMP，{len(problems)} 个问题")
    for problem in problems:
        print(problem)
    return int(bool(problems))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Usage: check_index.py TIMELINE.md [ARCHIVE.md ...]")
    sys.exit(check([Path(arg) for arg in sys.argv[1:]]))
