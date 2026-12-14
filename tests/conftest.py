"""共用的 pytest 設定。瀏覽器引擎由環境變數 KLA_ENGINE 決定（chromium 預設；CI 另跑 webkit）。"""
import os, pathlib, sys, pytest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import httpserve

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
ENGINE = os.environ.get("KLA_ENGINE", "chromium")

@pytest.fixture(scope="session")
def pw():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        yield p

@pytest.fixture(scope="session")
def browser(pw):
    b = getattr(pw, ENGINE).launch()
    yield b
    b.close()

@pytest.fixture
def page_factory(browser):
    """建立新的 context／page。每個 context 有獨立的 localStorage。"""
    ctxs = []
    def make(width=820, height=1180, **kw):
        ctx = browser.new_context(viewport={"width": width, "height": height}, **kw)
        ctxs.append(ctx)
        page = ctx.new_page()
        page._kla_errors = []
        page.on("pageerror", lambda e: page._kla_errors.append(str(e)))
        return page
    yield make
    for c in ctxs:
        c.close()

def file_url(name):
    """dist/ 底下檔案的網址（經由本機 HTTP 伺服器，不用 file://）"""
    return httpserve.get().url(DIST / name)

def url_of(path):
    return httpserve.get().url(path)

PRELOAD_JS = """(kv => { if (window.name !== '__kla_preloaded__') { localStorage.clear(); for (const k in kv) localStorage.setItem(k, kv[k]); window.name = '__kla_preloaded__'; } })(%s);"""

def preload(page, url, kv):
    """在頁面腳本執行前寫入 localStorage（只做一次），再開啟頁面。
    不用「寫入後 reload」，因為 file:// 下 reload 可能讀不到剛寫入的值（測試會不穩定）。"""
    import json as _json
    page.context.add_init_script(PRELOAD_JS % _json.dumps(kv, ensure_ascii=False))
    page.goto(url)
