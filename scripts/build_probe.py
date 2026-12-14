#!/usr/bin/env python3
"""建置環境探針 A、B（TEST_STRATEGY §3.2）。輸出 dist/probe/env-probe-A.html、dist/probe/env-probe-B.html。
不需要字型、不連網路；只是把 probe-logic.js 內嵌進樣板並填入探針代號。"""
import pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "tools" / "env-probe"
DIST = ROOT / "dist" / "probe"   # 放在子目錄，避免被 smoke_test 當成 App

def version():
    try:
        h = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain", "tools/env-probe"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
        return h + ("+" if dirty else "")
    except Exception:
        return "unknown"

def main():
    tpl = (SRC / "probe.template.html").read_text(encoding="utf-8")
    logic = (SRC / "probe-logic.js").read_text(encoding="utf-8")
    for marker in ("/*__PROBE_LOGIC__*/", "__PROBE_ID__", "__PROBE_VERSION__"):
        if marker not in tpl:
            sys.exit(f"樣板缺少 {marker}")
    DIST.mkdir(parents=True, exist_ok=True)
    v = version()
    for pid in ("A", "B"):
        html = tpl.replace("/*__PROBE_LOGIC__*/", logic).replace("__PROBE_ID__", pid).replace("__PROBE_VERSION__", v)
        out = DIST / f"env-probe-{pid}.html"
        out.write_text(html, encoding="utf-8")
        print(f"[probe] 探針 {pid}：{out.relative_to(ROOT)}（{len(html.encode())//1024} KB，版本 {v}）")

if __name__ == "__main__":
    main()
