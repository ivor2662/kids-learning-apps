#!/usr/bin/env python3
"""
冒煙測試：用無頭瀏覽器把 dist/ 裡每個 App 走一遍，確認沒有 JavaScript 錯誤。
這不能取代 iPad 實機測試（見 docs/TESTING.md），只用來在發布前抓明顯的壞掉。

用法（先跑過 scripts/build.py）：
    pip install playwright && python3 -m playwright install chromium
    python3 scripts/smoke_test.py

檢查項目：
- 每個 App 能開啟，選一年級、三年級都能進首頁
- 每個練習按鈕都能進入、作答一題、回首頁
- 長按「家長」2 秒能進家長檢視
- 內嵌字型沒有收錄 emoji 字元（避免 iPhone 顯示 VS16 方框）
- 全程沒有 JavaScript 錯誤
截圖存在 test-output/。
"""
import base64
import io
import pathlib
import re
import sys

from fontTools.ttLib import TTFont
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
OUT = ROOT / "test-output"


def check_font(html: str) -> list:
    m = re.search(r"base64,([A-Za-z0-9+/=]+)", html)
    if not m:
        return ["找不到內嵌字型"]
    cmap = TTFont(io.BytesIO(base64.b64decode(m.group(1)))).getBestCmap()
    bad = [hex(c) for c in (0xFE0F, 0x2600, 0x270D) if c in cmap]
    return [f"字型收錄了 emoji 字元 {', '.join(bad)}"] if bad else []


def visible(page, sel):
    loc = page.locator(sel)
    return loc.count() > 0 and loc.first.is_visible()


def run_app(page, path: pathlib.Path) -> list:
    errors = []
    page.on("pageerror", lambda e: errors.append(f"JS 錯誤：{e}"))
    page.on("dialog", lambda d: d.accept())
    page.goto(path.as_uri())
    page.wait_for_timeout(300)
    name = path.stem

    if page.locator("[data-kid]").count() == 0:  # 第十課試作版沒有選孩子，只檢查能開啟
        page.screenshot(path=str(OUT / f"{name}-home.png"), full_page=True)
        return errors

    for kid in ("g3", "g1"):
        page.click(f"[data-kid={kid}]")
        if visible(page, "#g1GoBtn"):  # 自然、社會的一年級提示
            page.click("#g1GoBtn")
        if not visible(page, "#scrHome"):
            errors.append(f"{kid} 進不了首頁")
            continue
        page.screenshot(path=str(OUT / f"{name}-{kid}-home.png"), full_page=True)
        acts = [a for a in page.locator("[data-act]").all() if a.is_visible()]
        for i in range(len(acts)):
            btn = [a for a in page.locator("[data-act]").all() if a.is_visible()][i]
            act = btn.get_attribute("data-act")
            btn.click()
            page.wait_for_timeout(150)
            if visible(page, ".screen.on .opt"):
                page.locator(".screen.on .opt").first.click()
            elif visible(page, "#card"):
                page.click("#card")
            page.screenshot(path=str(OUT / f"{name}-{kid}-{act}.png"))
            back = page.locator(".screen.on [data-home], .screen.on .back")
            if back.count():
                back.first.click()
            else:
                errors.append(f"{kid}/{act} 找不到回首頁")
        # 家長檢視：長按 2 秒
        box = page.locator("#parentBtn").bounding_box()
        page.mouse.move(box["x"] + 8, box["y"] + 8)
        page.mouse.down()
        page.wait_for_timeout(2200)
        page.mouse.up()
        if not visible(page, "#scrParent"):
            errors.append("長按 2 秒進不了家長檢視")
        else:
            page.screenshot(path=str(OUT / f"{name}-parent.png"), full_page=True)
            page.locator("#scrParent [data-home]").first.click()
        page.click("#switchKidBtn")
    return errors


def main() -> int:
    files = sorted(DIST.glob("*.html"))
    if not files:
        print("dist/ 沒有檔案，請先執行 python3 scripts/build.py", file=sys.stderr)
        return 1
    OUT.mkdir(exist_ok=True)
    failed = 0
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for f in files:
            page = browser.new_page(viewport={"width": 820, "height": 1180}, has_touch=True)
            errs = check_font(f.read_text(encoding="utf-8")) + run_app(page, f)
            page.close()
            print(("✗ " if errs else "✓ ") + f.name)
            for e in errs:
                print("    " + e)
            failed += bool(errs)
        browser.close()
    print(f"\n{len(files) - failed} / {len(files)} 通過，截圖在 test-output/")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
