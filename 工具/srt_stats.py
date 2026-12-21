#!/usr/bin/env python3
"""从字幕文件（.srt）算出语言层的几个数：每分钟字数、每句字数分布、说话占比。

用法：
    python 工具/srt_stats.py 视频1.srt 视频2.srt 视频3.srt --duration 132 128 150

--duration 是每条视频的总秒数（可选，给了才能算说话占比）。
只用 Python 标准库，不需要装别的。
"""
import argparse
import re
import statistics
import sys

TIME = re.compile(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)")
HAN = re.compile(r"[\u4e00-\u9fff]")


def secs(h, m, s, ms):
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000


def parse(path):
    items, cur = [], None
    with open(path, encoding="utf-8-sig") as f:
        for line in f:
            line = line.strip()
            m = TIME.search(line)
            if m:
                g = m.groups()
                cur = [secs(*g[:4]), secs(*g[4:]), ""]
                items.append(cur)
            elif line and not line.isdigit() and cur is not None:
                cur[2] += line
    return items


def stats(path, duration=None):
    items = parse(path)
    if not items:
        return None
    speak = sum(e - s for s, e, _ in items)
    chars = [len(HAN.findall(t)) or len(t) for _, _, t in items]
    total = sum(chars)
    out = {
        "文件": path,
        "句数": len(items),
        "每分钟字数": round(total / (speak / 60), 1) if speak else 0,
        "每句字数中位": statistics.median(chars),
        "每句字数范围": [min(chars), max(chars)],
    }
    if duration:
        out["说话占比"] = round(speak / duration, 2)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("srt", nargs="+")
    ap.add_argument("--duration", nargs="*", type=float, default=[])
    a = ap.parse_args()
    rows = []
    for i, p in enumerate(a.srt):
        d = a.duration[i] if i < len(a.duration) else None
        r = stats(p, d)
        if r:
            rows.append(r)
            print(r)
    if len(rows) >= 2:
        def rng(k):
            v = [r[k] for r in rows if k in r]
            return [min(v), max(v)] if v else None
        print("\n可以填进模板「数字」的区间：")
        print({"每分钟字数": rng("每分钟字数"), "每句字数": [min(r["每句字数范围"][0] for r in rows), max(r["每句字数范围"][1] for r in rows)], "旁白占比": rng("说话占比")})
    elif len(rows) < 3:
        print("\n提醒：至少量 3 条再定区间。", file=sys.stderr)


if __name__ == "__main__":
    main()
