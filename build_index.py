#!/usr/bin/env python3
"""把 manifest.json 注入模板，生成 index.html。"""
import json, os

ROOT = os.path.dirname(os.path.abspath(__file__))
MAN = json.load(open(os.path.join(ROOT, "manifest.json"), encoding="utf-8"))
TPL = os.path.join(ROOT, "ui", "index.template.html")
OUT = os.path.join(ROOT, "index.html")


def dir_size(*paths):
    total = 0
    for p in paths:
        for dirpath, _, files in os.walk(p):
            for f in files:
                total += os.path.getsize(os.path.join(dirpath, f))
    return total


def main():
    size_mb = round(dir_size(os.path.join(ROOT, "sims"), os.path.join(ROOT, "assets")) / 1024 / 1024)
    subjects = {s for it in MAN["sims"] for s in it["subjects"]}
    data = json.dumps(MAN["sims"], ensure_ascii=False, separators=(",", ":"))
    html = open(TPL, encoding="utf-8").read()
    for k, v in {
        "__SIM_DATA__": data,
        "__COUNT__": str(len(MAN["sims"])),
        "__SUBJ_N__": str(len(subjects)),
        "__SIZE_MB__": str(size_mb),
    }.items():
        html = html.replace(k, v)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"生成 {OUT}  {len(html)/1024:.0f} KB  模拟 {len(MAN['sims'])} 个  {size_mb} MB")


if __name__ == "__main__":
    main()
