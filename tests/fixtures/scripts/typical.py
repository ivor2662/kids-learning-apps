"""F-02 typical：用 commit 9dcf568 的程式實際操作，產生真實的 v1 localStorage（TEST_STRATEGY §1.2）。

- 固定亂數種子（取代 Math.random）與固定時間（Date），兩次產生的結果必須相同
- 劇本涵蓋每一種計分事件：自動批改答對、答錯、看答案後答對、看答案後答錯；
  閃卡記住了、還不熟；寫字看範字後自評（現行程式寫字一定要先看範字）；
  造句看與不看範例；國語認識生字；中途離開的回合；選課、選單元；kz:* 設定
用法：python3 tests/fixtures/scripts/typical.py [輸出路徑]
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))   # tests/：httpserve
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import httpserve
from base_build import build_base, BASE_COMMIT, ROOT
from playwright.sync_api import sync_playwright

SEED = 20261215
FIXED_TIME = "2026-12-10T19:30:00+08:00"   # 台北晚上；造句的 d 會是 UTC 的 2026-12-10
INIT = """(() => { let a = %d; Math.random = function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; })();""" % SEED

def vis(page, sel):
    loc = page.locator(sel)
    return loc.count() > 0 and loc.first.is_visible()

def home(page):
    page.locator(".screen.on [data-home]").first.click()

def pick_kid(page, kid):
    if vis(page, "#switchKidBtn") and not vis(page, "#scrPick"):
        page.click("#switchKidBtn")
    page.click(f"[data-kid={kid}]")
    if vis(page, "#g1GoBtn"):
        page.click("#g1GoBtn")

def start(page, act):
    page.locator(f"#scrHome [data-act={act}]").first.click()
    page.wait_for_timeout(60)

def play_quiz(page, modes, peek_btn, next_btn, opts_sel, limit=None):
    """modes 依題目輪流：c＝直接選第一個選項；c2＝選第二個；p+＝看答案後選對；p-＝看答案後選錯"""
    i = 0
    while not vis(page, "#scrDone"):
        if limit is not None and i >= limit:
            home(page); return
        m = modes[i % len(modes)]
        opts = page.locator(opts_sel)
        if m in ("p+", "p-"):
            page.click(peek_btn)
            right = page.locator(opts_sel + ".right")
            if m == "p+":
                right.first.click()
            else:
                n = opts.count()
                for k in range(n):
                    if "right" not in (opts.nth(k).get_attribute("class") or ""):
                        opts.nth(k).click(); break
        else:
            opts.nth(1 if m == "c2" else 0).click()
        page.click(next_btn)
        page.wait_for_timeout(30)
        i += 1
    home(page)

def play_write(page, modes, limit=None):
    i = 0
    while not vis(page, "#scrDone"):
        if limit is not None and i >= limit:
            home(page); return
        page.click("#writePeekBtn")
        page.click("#gotItBtn" if modes[i % len(modes)] == "k" else "#missedBtn")
        page.wait_for_timeout(30)
        i += 1
    home(page)

def play_cards_guoyu(page, n):
    for _ in range(n):
        page.click("#cardNextBtn")
    home(page)

def play_flash(page, modes, limit=None):
    i = 0
    while not vis(page, "#scrDone"):
        if limit is not None and i >= limit:
            home(page); return
        page.click("#card")
        page.click("#knowBtn" if modes[i % len(modes)] == "k" else "#weakBtn")
        page.wait_for_timeout(30)
        i += 1
    home(page)

def play_compose(page, peeks):
    for pk in peeks:
        if pk:
            page.click("#compPeekBtn")
        w = page.inner_text("#compWord").strip()
        page.fill("#compText", f"我們一起學{w}。")
        page.click("#compSaveBtn")
        page.wait_for_timeout(800)
    home(page)

def set_range(page, sel, value):
    page.evaluate("([s,v]) => { const e = document.querySelector(s); e.value = v; e.dispatchEvent(new Event('input', {bubbles:true})); e.dispatchEvent(new Event('change', {bubbles:true})); }", [sel, value])

def chip(page, box, text):
    page.locator(f"#{box} .chip", has_text=text).first.click()

def generate(dist: pathlib.Path) -> dict:
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": 820, "height": 1180}, has_touch=True)
        ctx.add_init_script(INIT)
        page = ctx.new_page()
        page.clock.set_fixed_time(FIXED_TIME)
        page.on("dialog", lambda d: d.accept())
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        # 先清空（file:// 下三個 App 共用同一個 localStorage）
        page.goto(httpserve.get().url(dist / "guoyu-nanyi3.html"))
        page.evaluate("() => localStorage.clear()")
        page.reload()

        # ---- 國語：三年級 ----
        pick_kid(page, "g3")
        page.locator(".themeBtn").first.click()           # kz:theme
        set_range(page, "#rate", "0.9")                   # kz:rate
        chip(page, "lessonChips", "第10課")                # guoyu-nanyi3:lesson:g3 = 10
        start(page, "zhuyin");  play_quiz(page, ["c", "p+", "c2", "p-", "c"], "#quizPeekBtn", "#quizNextBtn", "#quizOpts .opt")
        start(page, "listen");  play_quiz(page, ["c2", "c", "p+"], "#quizPeekBtn", "#quizNextBtn", "#quizOpts .opt")
        chip(page, "lessonChips", "全部")
        start(page, "vocab");   play_quiz(page, ["c", "c2"], "#quizPeekBtn", "#quizNextBtn", "#quizOpts .opt", limit=4)   # 中途離開
        start(page, "handwrite")
        page.click("#stylusBtn")                          # kz:stylus = 1
        play_write(page, ["k", "w", "k"])
        start(page, "cards");   play_cards_guoyu(page, 3)
        start(page, "compose"); play_compose(page, [False, True])
        # ---- 國語：一年級 ----
        pick_kid(page, "g1")
        start(page, "zhuyin");  play_quiz(page, ["c", "c2", "p+"], "#quizPeekBtn", "#quizNextBtn", "#quizOpts .opt")
        start(page, "handwrite"); play_write(page, ["k", "k", "w"])
        start(page, "listen");  play_quiz(page, ["c"], "#quizPeekBtn", "#quizNextBtn", "#quizOpts .opt", limit=3)

        # ---- 自然 ----
        page.goto(httpserve.get().url(dist / "ziran-kh3.html"))
        pick_kid(page, "g3")
        chip(page, "unitChips", "第二單元")
        start(page, "flash"); play_flash(page, ["k", "w", "k", "k"])
        start(page, "match"); play_quiz(page, ["c", "p+", "c2", "p-"], "#matchPeekBtn", "#matchNextBtn", "#matchOpts .opt")
        chip(page, "unitChips", "全部")
        start(page, "match"); play_quiz(page, ["c2"], "#matchPeekBtn", "#matchNextBtn", "#matchOpts .opt", limit=4)
        pick_kid(page, "g1")                               # 一年級按「我還是要玩」
        start(page, "flash"); play_flash(page, ["k", "w"], limit=5)

        # ---- 社會 ----
        page.goto(httpserve.get().url(dist / "shehui-kh3.html"))
        pick_kid(page, "g3")
        start(page, "flash"); play_flash(page, ["w", "k", "k"])
        start(page, "match"); play_quiz(page, ["c", "c", "p+", "c2"], "#matchPeekBtn", "#matchNextBtn", "#matchOpts .opt")

        keys = page.evaluate("() => { const o = {}; for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); o[k] = localStorage.getItem(k); } return o; }")
        b.close()
    if errors:
        sys.exit("產生 F-02 時發生 JS 錯誤：" + "; ".join(errors))
    return dict(sorted(keys.items()))

def main():
    out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "tests" / "fixtures" / "F-02-typical.json"
    dist = build_base()
    keys = generate(dist)
    fx = {
        "_meta": {
            "id": "F-02", "name": "typical", "source": f"generated-from-{BASE_COMMIT}",
            "generator": "tests/fixtures/scripts/typical.py", "seed": SEED, "fixedTime": FIXED_TIME,
            "description": "兩個按鈕、三個 App 各練數回合，涵蓋每一種計分事件與 kz:* 設定"
        },
        "keys": keys,
        "decisions": {
            "enrollmentConfirmed": {"115-1": True},
            "assign": {k: ("kid_p857a5" if k.endswith(":g1") else "kid_c9ucty") for k in keys if k.endswith((":115-1:g1", ":115-1:g3"))}
        }
    }
    out.write_text(json.dumps(fx, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"F-02：{len(keys)} 個 key → {out.relative_to(ROOT) if out.is_relative_to(ROOT) else out}")

if __name__ == "__main__":
    main()
