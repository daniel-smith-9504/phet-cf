#!/usr/bin/env python3
"""从 PhET 元数据生成离线包清单 manifest.json（需联网拉取元数据）"""
import json, os, re

ROOT = os.path.dirname(os.path.abspath(__file__))
META = os.path.join(ROOT, ".metadata.json")
OUT = os.path.join(ROOT, "manifest.json")
META_URL = "https://phet.colorado.edu/services/metadata/1.3/simulations?format=json"

SUBJECT_ROOTS = {"4": "物理", "13": "化学", "12": "生物", "14": "地球与空间", "15": "数学与统计"}
SUBJECT_EN = {"物理": "Physics", "化学": "Chemistry", "生物": "Biology",
             "地球与空间": "Earth & Space", "数学与统计": "Math & Statistics"}


def main():
    if not os.path.exists(META):
        import requests
        print("下载 PhET 元数据…")
        r = requests.get(META_URL, timeout=(15, 120))
        r.raise_for_status()
        with open(META, "w", encoding="utf-8") as f:
            f.write(r.text)
    d = json.load(open(META, encoding="utf-8"))
    cats = d["categories"]

    def ancestor_root(cid):
        seen = set()
        cur = str(cid)
        while cur and cur in cats and cur not in seen:
            seen.add(cur)
            p = str(cats[cur]["parent"])
            if p in ("1", "", "None"):
                return cur
            cur = p
        return None

    def name_of(cid, lang="zh_CN"):
        cid = str(cid)
        if cid not in cats:
            return None
        for s in cats[cid]["strings"]:
            if lang in s:
                return s[lang]
        return cats[cid]["name"]

    items = []
    for pr in d["projects"]:
        full = pr["name"]
        if not full.startswith("html/"):
            continue
        slug = full.split("/")[-1]
        sim = pr["simulations"][0]
        locs = sim.get("localizedSimulations", {})
        en = locs.get("en", {})
        lang = "zh_CN" if "zh_CN" in locs else "en"
        zh = locs.get(lang, en)
        if not zh.get("runUrl"):
            continue
        subj = set()
        for sid in sim.get("subjects", []):
            root = ancestor_root(sid)
            if root in SUBJECT_ROOTS:
                subj.add(SUBJECT_ROOTS[root])
        if not subj:
            subj.add("其他")
        items.append({
            "slug": slug,
            "id": sim["id"],
            "title": zh.get("title") or en.get("title") or slug,
            "title_en": en.get("title") or slug,
            "desc": re.sub(r"<[^>]+>", "", (zh.get("description") or en.get("description") or "")).strip(),
            "desc_en": re.sub(r"<[^>]+>", "", en.get("description") or "").strip(),
            "subjects": sorted(subj),
            "grade_low": sim.get("lowGradeLevel"),
            "grade_high": sim.get("highGradeLevel"),
            "run_url": zh["runUrl"],
            "lang": lang,
            "version": pr["version"]["string"],
            "file": f"sims/{slug}/{slug}_{lang}.html",
            "thumb": f"assets/thumbs/{slug}.png",
        })
    # 应用人工中文翻译，覆盖官方缺失的中文标题/简介
    tr_path = os.path.join(ROOT, "translations.json")
    applied = 0
    if os.path.exists(tr_path):
        tr = json.load(open(tr_path, encoding="utf-8"))
        for it in items:
            t = tr.get(it["slug"])
            if not t:
                continue
            if t.get("title"):
                it["title"] = t["title"]
            if t.get("desc"):
                it["desc"] = t["desc"]
            applied += 1
    print("应用翻译条目:", applied)

    items.sort(key=lambda x: x["title"])
    data = {"count": len(items), "subjects": list(SUBJECT_EN.items()), "sims": items}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    from collections import Counter
    print("总计", len(items))
    print(Counter(s for it in items for s in it["subjects"]))
    print("无中文标题:", [it["slug"] for it in items if it["title_en"] == it["title"]][:10])
    print("缺失描述:", sum(1 for it in items if not it["desc"]))


if __name__ == "__main__":
    main()
