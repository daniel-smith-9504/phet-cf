#!/usr/bin/env python3
"""把 translations.json 中的中文标题/简介写入 manifest.json（可重复执行）。"""
import json, os

ROOT = os.path.dirname(os.path.abspath(__file__))
MAN = os.path.join(ROOT, "manifest.json")
TR = os.path.join(ROOT, "translations.json")


def main():
    m = json.load(open(MAN, encoding="utf-8"))
    tr = json.load(open(TR, encoding="utf-8"))
    n = 0
    for it in m["sims"]:
        t = tr.get(it["slug"])
        if not t:
            continue
        if t.get("title"):
            it["title"] = t["title"]
        if t.get("desc"):
            it["desc"] = t["desc"]
        n += 1
    with open(MAN, "w", encoding="utf-8") as f:
        json.dump(m, f, ensure_ascii=False, indent=1)
    print("已应用翻译：", n, "条")


if __name__ == "__main__":
    main()
