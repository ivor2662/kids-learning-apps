"""T-REG 的擷取工具（TEST_STRATEGY §1.4）。

對一份建置結果（dist 目錄）逐一走過固定的畫面清單，每個畫面擷取：
  dom      可見文字、按鈕清單（文字、aria-label、disabled）、標題階層
  metrics  寫字格尺寸、按鈕觸控尺寸、實際使用的字型、是否有元素超出視窗
  regions  .screen.on 的每個直接子元素的截圖（分區像素比對用）
固定亂數種子與時間，localStorage 從空白開始，語音清單遮罩，所以同一份程式在同一個環境下結果固定。
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))   # tests/：httpserve
import httpserve

SEED = 424242
FIXED_TIME = "2026-12-10T19:30:00+08:00"
INIT = """(() => { let a = %d; Math.random = function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  try { Object.defineProperty(window.speechSynthesis, 'getVoices', { value: () => [] }); } catch (e) {} })();""" % SEED

# 遮罩：內容會隨環境變動的元素（語音清單與提示）
MASK = ["#voiceSel", "#voiceNote", "#voiceBox"]

DOM_JS = r"""
() => {
  const scr = document.querySelector('.screen.on');
  const vis = el => { const r = el.getBoundingClientRect(); const s = getComputedStyle(el); return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none'; };
  const masked = el => MASK.some(m => el.closest(m));
  const btns = [...scr.querySelectorAll('button, [role=button], input, select, textarea')].filter(vis).filter(e => !masked(e)).map(b => ({
    tag: b.tagName.toLowerCase(), id: b.id || null, text: (b.innerText || b.value || '').trim().replace(/\s+/g, ' '),
    aria: b.getAttribute('aria-label'), pressed: b.getAttribute('aria-pressed'), disabled: !!b.disabled }));
  const heads = [...scr.querySelectorAll('h1,h2,h3,h4')].filter(vis).map(h => h.tagName + ':' + h.innerText.trim().replace(/\s+/g, ' '));
  const clone = scr.cloneNode(true); MASK.forEach(m => clone.querySelectorAll(m).forEach(e => e.remove()));
  return { screen: scr.id, text: scr.innerText.replace(/[ \t]+/g, ' ').replace(/\n+/g, '\n').trim(), buttons: btns, headings: heads };
}
""".replace("MASK", json.dumps(MASK))

METRICS_JS = r"""
() => {
  const scr = document.querySelector('.screen.on');
  const vis = el => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0 && getComputedStyle(el).visibility !== 'hidden'; };
  const out = { screen: scr.id, vw: innerWidth, vh: innerHeight };
  const cell = document.getElementById('cell');
  if (cell && vis(cell)) { const r = cell.getBoundingClientRect(); out.cell = { w: Math.round(r.width), h: Math.round(r.height), expected: Math.round(Math.min(innerWidth * 0.92, innerHeight * 0.62, 520)) }; }
  out.targets = [...scr.querySelectorAll('button')].filter(vis).map(b => { const r = b.getBoundingClientRect(); return { id: b.id || (b.innerText || '').trim().slice(0, 12), w: Math.round(r.width), h: Math.round(r.height) }; });
  out.fontFamily = getComputedStyle(document.body).fontFamily;
  out.kaiLoaded = [...document.fonts].some(f => /Kai/i.test(f.family) && f.status === 'loaded');
  out.overflowX = document.documentElement.scrollWidth > innerWidth + 1;
  return out;
}
"""

def _vis(page, sel):
    loc = page.locator(sel)
    return loc.count() > 0 and loc.first.is_visible()

def _home(page):
    page.locator(".screen.on [data-home]").first.click()

def _pick(page, kid):
    if not _vis(page, "#scrPick"):
        page.click("#switchKidBtn")
    page.click(f"[data-kid={kid}]")

def _parent(page):
    box = page.locator("#parentBtn").bounding_box()
    page.mouse.move(box["x"] + 8, box["y"] + 8); page.mouse.down(); page.wait_for_timeout(2200); page.mouse.up()

def _acts(page):
    return [a.get_attribute("data-act") for a in page.locator("#scrHome [data-act]").all() if a.is_visible()]

def screens_for(app):
    """回傳 [(名稱, 動作函式)]。每個動作從前一個畫面出發，結束時停在要擷取的畫面。"""
    steps = [("pick", lambda p: None)]
    if app == "guoyu-nanyi3":
        for kid in ("g3", "g1"):
            steps.append((f"{kid}-home", lambda p, k=kid: _pick(p, k)))
            steps.append((f"{kid}-ACTS", None))          # 由 capture 展開各練習
            steps.append((f"{kid}-parent", lambda p: _parent(p)))
            steps.append((f"{kid}-back", lambda p: _home(p)))
    else:
        steps.append(("g3-home", lambda p: _pick(p, "g3")))
        steps.append(("g3-ACTS", None))
        steps.append(("g3-parent", lambda p: _parent(p)))
        steps.append(("g3-back", lambda p: _home(p)))
        steps.append(("g1-note", lambda p: (p.click("#switchKidBtn"), p.click("[data-kid=g1]"))))
        steps.append(("g1-home", lambda p: p.click("#g1GoBtn")))
    return steps

def capture(dist: pathlib.Path, browser, out_png: pathlib.Path = None, apps=("guoyu-nanyi3", "ziran-kh3", "shehui-kh3")):
    """回傳 {畫面鍵: {dom, metrics, regions: {名稱: png bytes}}}"""
    result = {}
    for app in apps:
        for vw, vh, tag in ((820, 1180, "p"), (1180, 820, "l")):
            ctx = browser.new_context(viewport={"width": vw, "height": vh}, has_touch=True, device_scale_factor=1)
            ctx.add_init_script(INIT)
            page = ctx.new_page()
            page.clock.set_fixed_time(FIXED_TIME)
            page.on("dialog", lambda d: d.dismiss())
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(httpserve.get().url(dist / f"{app}.html"))
            page.evaluate("() => localStorage.clear()"); page.reload()
            page.evaluate("() => document.fonts.ready")

            def grab(name):
                page.wait_for_timeout(80)
                key = f"{app}/{tag}/{name}"
                regs = {}
                kids = page.locator(".screen.on > *")
                for i in range(kids.count()):
                    el = kids.nth(i)
                    if not el.is_visible():
                        continue
                    ident = el.evaluate("e => e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (e.className && typeof e.className === 'string' ? '.' + e.className.trim().split(/\\s+/).join('.') : '')")
                    png = el.screenshot(mask=[page.locator(m) for m in MASK], animations="disabled")
                    regs[f"{i:02d}-{ident}"] = png
                    if out_png:
                        f = out_png / app / tag / name / f"{i:02d}.png"; f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(png)
                result[key] = {"dom": page.evaluate(DOM_JS), "metrics": page.evaluate(METRICS_JS), "regions": regs}

            for name, act in screens_for(app):
                if name.endswith("-ACTS"):
                    kid = name.split("-")[0]
                    for a in _acts(page):
                        page.locator(f"#scrHome [data-act={a}]").first.click()
                        grab(f"{kid}-{a}")
                        _home(page)
                    continue
                if act:
                    act(page)
                if name.endswith("-back"):
                    continue
                # 橫向只擷取寫字畫面以外會很多；橫向只取首頁與寫字（2-3 需要）
                if tag == "l" and not name.endswith("-home"):
                    continue
                grab(name)
            if tag == "l" and app == "guoyu-nanyi3":
                pass
            if errors:
                raise RuntimeError(f"{app} {tag} JS 錯誤：{errors}")
            ctx.close()
    return result

def landscape_write(dist, browser):
    """橫向寫字畫面（2-3 的基準）：單獨擷取，避免上面流程太長"""
    out = {}
    ctx = browser.new_context(viewport={"width": 1180, "height": 820}, has_touch=True, device_scale_factor=1)
    ctx.add_init_script(INIT)
    page = ctx.new_page(); page.clock.set_fixed_time(FIXED_TIME)
    page.goto(httpserve.get().url(dist / "guoyu-nanyi3.html")); page.evaluate("() => localStorage.clear()"); page.reload()
    for kid in ("g3", "g1"):
        _pick(page, kid)
        page.locator("#scrHome [data-act=handwrite]").first.click(); page.wait_for_timeout(80)
        peek = page.locator("#writePeekBtn").bounding_box()
        out[f"guoyu-nanyi3/l/{kid}-handwrite"] = {"metrics": page.evaluate(METRICS_JS), "peekBottom": round(peek["y"] + peek["height"]), "vh": 820}
        _home(page)
    ctx.close()
    return out

def summarize(result):
    """寫入 repo 的基準：只存 DOM 與量測值，不存圖片"""
    return {k: {"dom": v["dom"], "metrics": v["metrics"], "regions": sorted(v["regions"])} for k, v in sorted(result.items())}
