#!/usr/bin/env python3
"""下载 PhET HTML5 模拟（单文件 HTML + 缩略图），支持断点续传与重试。"""
import json, os, sys, time, re
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urljoin, urlparse

BASE = "https://phet.colorado.edu"
ROOT = os.path.dirname(os.path.abspath(__file__))
MAN = json.load(open(os.path.join(ROOT, "manifest.json"), encoding="utf-8"))
HEADERS = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                         "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"}


def fetch(url, dest, min_bytes=1000):
    if os.path.exists(dest) and os.path.getsize(dest) >= min_bytes:
        return os.path.getsize(dest), "skip"
    tmp = dest + ".part"
    last = None
    for attempt in range(4):
        try:
            r = requests.get(url, headers=HEADERS, timeout=(15, 120))
            if r.status_code != 200:
                last = f"HTTP {r.status_code}"
                time.sleep(1.5 * (attempt + 1))
                continue
            if len(r.content) < min_bytes:
                last = f"too small {len(r.content)}"
                time.sleep(1.5 * (attempt + 1))
                continue
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with open(tmp, "wb") as f:
                f.write(r.content)
            os.replace(tmp, dest)
            return len(r.content), "new"
        except Exception as e:
            last = repr(e)
            time.sleep(2 * (attempt + 1))
    return 0, f"FAIL {last}"


def job_html(it):
    name = os.path.basename(it["file"])
    url = BASE + it["run_url"]
    dest = os.path.join(ROOT, it["file"])
    size, st = fetch(url, dest, 100_000)
    return it["slug"], "html", size, st


def job_thumb(it):
    url = f"{BASE}/sims/html/{it['slug']}/latest/{it['slug']}-600.png"
    dest = os.path.join(ROOT, it["thumb"])
    size, st = fetch(url, dest, 500)
    return it["slug"], "thumb", size, st


def main():
    only = sys.argv[1] if len(sys.argv) > 1 else None
    items = [x for x in MAN["sims"] if not only or x["slug"] == only]
    tasks = []
    for it in items:
        tasks.append((job_html, it))
        tasks.append((job_thumb, it))
    ok = 0
    fails = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        fut = {ex.submit(fn, it): (fn, it) for fn, it in tasks}
        for i, f in enumerate(as_completed(fut), 1):
            fn, it = fut[f]
            try:
                slug, kind, size, st = f.result()
            except Exception as e:
                fails.append((it["slug"], "exception", repr(e)))
                continue
            if st.startswith("FAIL"):
                fails.append((slug, kind, st))
            else:
                ok += 1
            if i % 40 == 0:
                print(f"进度 {i}/{len(tasks)}  成功 {ok}  失败 {len(fails)}", flush=True)
    print(f"完成：成功 {ok}/{len(tasks)}，失败 {len(fails)}")
    for f_ in fails[:20]:
        print("  失败", f_)
    with open(os.path.join(ROOT, "download_report.json"), "w", encoding="utf-8") as fh:
        json.dump({"ok": ok, "total": len(tasks), "fails": fails}, fh, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
