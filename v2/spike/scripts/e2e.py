#!/usr/bin/env python3
"""驗證頁面的自動化測試（驗證項目 #10）。

原計畫用 Playwright WebKit；此環境無法下載 WebKit（網路設定擋住 cdn.playwright.dev），
依路線圖的失敗處理改用 Chromium，模擬 iPad Air 視窗（820×1180、觸控）。
用法：python3 scripts/e2e.py  （先 npm run build）
"""
import json
import pathlib
import sys

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
SHOTS = ROOT / "dist" / "shots"
SHOTS.mkdir(parents=True, exist_ok=True)

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print(("✓ " if ok else "✗ ") + name + (f"（{detail}）" if detail else ""))


def new_page(browser, external):
    ctx = browser.new_context(viewport={"width": 820, "height": 1180}, device_scale_factor=2, has_touch=True,
                              locale="zh-TW", user_agent="Mozilla/5.0 (iPad; CPU OS 18_7 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.7 Mobile/15E148 Safari/604.1")
    page = ctx.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)

    def route(r):
        url = r.request.url
        if url.startswith("file:") or url.startswith("data:") or url.startswith("blob:"):
            r.continue_()
        else:
            external.append(url)
            r.abort()

    ctx.route("**/*", route)
    return ctx, page, errors


def test_size(browser):
    external = []
    ctx, page, errors = new_page(browser, external)
    url = (DIST / "spike-size.html").as_uri()
    page.goto(url)
    page.wait_for_selector("#now .big", timeout=20000)
    ms = page.inner_text("#now .big")
    check("size：頁面載入並顯示開啟時間", True, ms)
    check("size：兩張孩子卡片", page.locator(".kid").count() == 2)
    check("size：正楷體已載入", page.evaluate("document.fonts.check('20px KaiSub','秋')"))
    page.click(".kid >> nth=0")
    check("size：點孩子後出現題目", page.locator("#sample .q").count() == 6)
    page.click("#envPicker [data-env='Safari']")
    page.reload()
    page.wait_for_selector("#now .big")
    runs = page.evaluate("JSON.parse(localStorage.getItem('klv2spike:size:runs:Safari')||'[]').length")
    check("size：開啟紀錄存進 localStorage", runs >= 1, f"{runs} 筆")
    page.screenshot(path=str(SHOTS / "size.png"), full_page=False)
    check("size：沒有外部請求", not external, ", ".join(external[:3]))
    check("size：沒有頁面錯誤", not errors, "; ".join(errors[:3]))
    ctx.close()


def pen(page, kind, pts, pressure=0.5, pid=7):
    """在寫字格上派送 PointerEvent。"""
    page.evaluate("""([kind, pts, pressure, pid]) => {
      const cv = document.getElementById('pad');
      const r = cv.getBoundingClientRect();
      const ev = (type, [x, y], p) => cv.dispatchEvent(new PointerEvent(type, {
        bubbles: true, cancelable: true, pointerId: pid, pointerType: kind, isPrimary: true,
        clientX: r.left + x * r.width, clientY: r.top + y * r.height, pressure: p }));
      ev('pointerdown', pts[0], pressure);
      pts.slice(1).forEach((pt, i) => ev('pointermove', pt, Math.min(1, pressure + i * 0.08)));
      ev('pointerup', pts[pts.length - 1], 0);
    }""", [kind, pts, pressure, pid])


def test_tools(browser):
    external = []
    ctx, page, errors = new_page(browser, external)
    url = (DIST / "spike-tools.html").as_uri()
    page.goto(url)
    page.wait_for_selector("#compatSum:not(:empty)", timeout=20000)
    page.click("#envPicker [data-env='Safari']")

    # 儲存與隔離
    check("tools：localStorage 可用且自動隔離測試通過", "通過" in page.inner_text("#stAvail"))
    page.click("[data-st='a']"); page.click("[data-st='a']"); page.click("[data-st='b']")
    page.reload(); page.wait_for_selector("#compatSum:not(:empty)")
    t = page.inner_text("#stTable")
    check("tools：重新整理後兩個孩子的筆數保留", "2 筆" in t and "1 筆" in t, t.replace("\n", " "))
    check("tools：顯示「資料和上次離開時一致」", "一致" in page.inner_text("#stLoad"))
    page.click("[data-st='resetB']")
    t = page.inner_text("#stTable")
    check("tools：重設三年級不影響一年級", "2 筆" in t and "0 筆" in t, t.replace("\n", " "))

    # 相容
    s = page.inner_text("#compatSum")
    check("tools：相容檢查（Chromium）", s.startswith("16／16") and "錯誤0個" in s.replace(" ", ""), s)

    # 寫字板
    page.locator("#pad").scroll_into_view_if_needed()
    pen(page, "pen", [[0.2, 0.2], [0.4, 0.3], [0.6, 0.5], [0.7, 0.7]], 0.2)
    pen(page, "pen", [[0.3, 0.6], [0.5, 0.6], [0.7, 0.6]], 0.5, pid=8)
    pen(page, "touch", [[0.1, 0.9], [0.9, 0.1]], 0.5, pid=9)
    stats = page.evaluate("JSON.parse(localStorage.getItem('klv2spike:results:Safari'))['6'].auto")
    check("tools：筆輸入被辨識", stats["penDown"] == 2, f"pen {stats['penDown']}")
    check("tools：觸控筆模式忽略手指", stats["ignoredTouch"] == 1, f"忽略 {stats['ignoredTouch']}")
    check("tools：記錄筆壓範圍", stats["pressureMin"] is not None and stats["pressureMax"] > stats["pressureMin"],
          f"{stats['pressureMin']}～{stats['pressureMax']}")
    page.click("[data-tool='eraser']")
    pen(page, "pen", [[0.4, 0.3]], 0.5, pid=10)
    stats = page.evaluate("JSON.parse(localStorage.getItem('klv2spike:results:Safari'))['6'].auto")
    check("tools：橡皮擦擦掉筆畫", stats["erased"] == 1, f"擦掉 {stats['erased']}")
    page.click("[data-tool='pen']")
    page.click("#padGhost")
    page.locator("#padsec").screenshot(path=str(SHOTS / "pad.png"))

    # 備份：複製（headless 沒有剪貼簿權限時會放進文字框）→ 改資料 → 從文字還原
    page.click("[data-bk='copy']")
    page.wait_for_function("document.getElementById('bkText').value.length > 10")
    page.click("[data-st='a']")
    page.click("[data-bk='paste']")
    page.wait_for_selector("#stAvail")
    page.wait_for_selector("#compatSum:not(:empty)")
    t = page.inner_text("#stTable")
    check("tools：從備份文字還原", "2 筆" in t, t.replace("\n", " "))

    # 離線：載入後斷網仍可操作
    ctx.set_offline(True)
    page.evaluate("dispatchEvent(new Event('offline'))")
    page.click("[data-st='b']")
    check("tools：離線時仍可寫入", "1 筆" in page.inner_text("#stTable"))
    ctx.set_offline(False)

    # hash
    page.click("[data-hash='plain']")
    page.wait_for_timeout(1200)
    page.wait_for_selector("#compatSum:not(:empty)")
    out = page.inner_text("#hashOut")
    check("tools：hash 測試可執行（本機 file:// 結果僅供參考）", "仍在" in out or "變成" in out, out.replace("\n", " "))

    page.goto(url)
    page.wait_for_selector("#compatSum:not(:empty)")
    page.screenshot(path=str(SHOTS / "tools-top.png"))
    check("tools：沒有外部請求", not external, ", ".join(external[:3]))
    check("tools：沒有頁面錯誤", not errors, "; ".join(errors[:3]))
    ctx.close()


def main():
    with sync_playwright() as p:
        import os
        browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"))
        test_size(browser)
        test_tools(browser)
        browser.close()
    failed = [r for r in results if not r[1]]
    print(f"\n{len(results) - len(failed)}／{len(results)} 通過")
    (DIST / "e2e-result.json").write_text(json.dumps([{"name": n, "ok": o, "detail": d} for n, o, d in results], ensure_ascii=False, indent=1))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
