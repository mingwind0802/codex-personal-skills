"""Render the read-only task and topic views of independent Markdown IMP records."""
import argparse
from collections import defaultdict
from datetime import date
from pathlib import Path
import re

MARKER = "<!-- Generated from improvements/IMP-*.md by build_index.py -->"
TOPIC = re.compile(r"\[([^\]]+)\]\(topics/([a-z0-9-]+)\.md\)")
STATES = ("进行中", "暂停", "已完成", "已放弃")


def load(folder):
    records = []
    subjects = {}
    for path in sorted(folder.glob("IMP-*.md")):
        with path.open(encoding="utf8") as src:
            anchor, title, _, meta, _, result = (src.readline().strip() for _ in range(6))
        key = path.stem
        if not re.fullmatch(r"IMP-\d{8}-\d+", key) or anchor != f'<a id="{key.lower()}"></a>':
            raise ValueError(f"{path} 的编号与锚点不一致")
        fields = meta.split(" · ")
        if not (title.startswith(f"# {key} — ") and len(fields) >= 3 and fields[0] in STATES
                and result.startswith("> ") and "|" not in title + result):
            raise ValueError(f"{path} 缺少标题、状态、日期、主题或单行摘要")
        changed = date.fromisoformat(fields[1])
        topics = []
        for term in fields[2:]:
            match = TOPIC.fullmatch(term)
            if not match:
                raise ValueError(f"{path} 主题链接格式错误 {term}")
            name, slug = match.groups()
            if subjects.setdefault(slug, name) != name or slug in topics:
                raise ValueError(f"{path} 主题名称冲突或重复 {term}")
            topics.append(slug)
        records.append((changed, key, title.split(" — ", 1)[1], fields[0], result[2:], topics))
    if not records:
        raise ValueError(f"{folder} 没有 IMP 记录")
    return sorted(records, reverse=True), subjects


def views(folder):
    records, subjects = load(folder)
    groups = defaultdict(list)
    pages = defaultdict(list)
    for changed, key, title, state, result, topics in records:
        group = state if state in STATES[:2] else "最近关闭"
        link = f"{key}.md#{key.lower()}"
        groups[group].append(f"| {changed} | [{key}](improvements/{link}) | {title} | {state} | {result} |")
        for slug in topics:
            pages[slug].append(f"- [{title}](../{link})　{state} · {changed}\n\n  {result}")
    home = "[按问题查找](improvements/README.md)"
    lines = [MARKER, "# 任务进展", "", home + " · 按最近实质进展排序，进行中包含待验证任务。关闭后仍可从主题页查找。"]
    for group in ("进行中", "暂停", "最近关闭"):
        rows = groups[group]
        if group == "最近关闭":
            rows = rows[:30]
        if rows:
            lines.extend(["", "## " + group, "", "| 更新 | 记录 | 问题 | 状态 | 结果与下一步 |",
                          "|---|---|---|---|---|", *rows])
    yield folder.parent / "improvements-timeline.md", "\n".join(lines) + "\n"
    for slug, rows in pages.items():
        header = [MARKER, "# " + subjects[slug], "",
                  "[按问题查找](../README.md) · [任务进展](../../improvements-timeline.md)", ""]
        yield folder / "topics" / (slug + ".md"), "\n".join(header) + "\n" + "\n\n".join(rows) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", type=Path, default=Path.cwd())
    parser.add_argument("--write", action="store_true", help="update generated views")
    args = parser.parse_args()
    folder = args.root / "improvements"
    rendered = dict(views(folder))
    changed = []
    for path, text in rendered.items():
        current = path.read_text(encoding="utf8") if path.exists() else ""
        if current and not current.startswith(MARKER):
            raise ValueError(f"保留手写文档，请先整合 {path}")
        if current != text:
            changed.append(path)
    for path in changed:
        if args.write:
            path.parent.mkdir(exist_ok=True)
            path.write_text(rendered[path], encoding="utf8")
        else:
            print("待更新", path)
    print(f"{len(rendered)-1} 个主题，{len(changed)} 份索引有变化")
    return int(bool(changed) and not args.write)


if __name__ == "__main__":
    raise SystemExit(main())
