#!/usr/bin/env python3
"""检查你填的模板缺了什么、哪些数字还是 0。

用法：
    python 工具/check_template.py 模板包/我的对标.json
"""
import json
import sys

REQUIRED = ["id", "name", "片型", "一句话", "人设层", "段落", "写稿规矩", "数字", "配乐", "画面", "文案", "调性"]


def walk(node, path=""):
    if isinstance(node, dict):
        for k, v in node.items():
            if k.startswith("_"):
                continue
            yield from walk(v, f"{path}.{k}" if path else k)
    elif isinstance(node, list):
        if node and all(isinstance(x, (int, float)) for x in node):
            yield path, node
        else:
            for i, v in enumerate(node):
                yield from walk(v, f"{path}[{i}]")
    else:
        yield path, node


def main(p):
    d = json.load(open(p, encoding="utf-8"))
    problems = [f"缺少字段：{k}" for k in REQUIRED if k not in d]
    for path, v in walk(d):
        if v in ("", 0, [0, 0]) or (isinstance(v, str) and v.startswith("_说明")):
            problems.append(f"还没填：{path}")
    rules = d.get("写稿规矩", [])
    if len(rules) < 5:
        problems.append(f"写稿规矩只有 {len(rules)} 条，建议 5–8 条")
    n = d.get("出处", {}).get("量了几条", 0)
    if n < 3:
        problems.append(f"只量了 {n} 条视频，建议 3 条以上再定区间")
    print("\n".join(problems) if problems else "模板完整 ✅")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "模板包/空模板.json")
