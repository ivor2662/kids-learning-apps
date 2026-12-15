"""HTTP timing and export regressions. Browser navigations are not device cold starts."""
import json
import os
import statistics
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright


def run(browser, base):
    ctx = browser.new_context(viewport={"width": 1112, "height": 795}, has_touch=True)
    page = ctx.new_page()
    page.set_default_timeout(12000)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    passed = page.locator('[data-v="pass"]')

    def report():
        return json.loads(page.locator("#exportPre").text_content())["results"]["1"]

    for n in range(1, 6):
        if n == 1:
            page.goto(base)
        else:
            page.reload()
        page.wait_for_selector("#now .big")
        entry = report()
        auto = entry["auto"]
        assert len(auto["last5"]) == auto["sampleCount"] == n
        if n < 5:
            assert passed.is_disabled() and auto["passTime"] is None
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    median = statistics.median(auto["last5"])
    print("five navigations (ms)", auto["last5"], median, flush=True)
    assert auto["median"] == median and auto["passTime"] == (median <= 3000)
    assert passed.is_enabled() == (median <= 3000)
    if passed.is_enabled():
        passed.click()
        assert report()["verdict"] == "pass"
    page.set_viewport_size({"width": 834, "height": 1112})
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.click('[data-env="主畫面 PWA"]')
    assert passed.is_disabled() and report()["auto"]["last5"] == []
    page.click('[data-env="Safari"]')
    assert report()["auto"]["last5"] == auto["last5"]
    page.click("#btnClearRuns")
    assert passed.is_disabled() and not report().get("verdict")
    assert report()["auto"]["passTime"] is None
    page.evaluate("""() => {
      const k = 'klv2spike:results:Safari';
      const r = JSON.parse(localStorage.getItem(k));
      r['1'].verdict = 'pass';
      localStorage.setItem(k, JSON.stringify(r));
    }""")
    page.reload()
    page.wait_for_selector("#now .big")
    assert not report().get("verdict") and report()["auto"]["sampleCount"] == 1
    assert not errors, errors
    ctx.close()
    print("PASS timing, report, environment, clear, stale verdict, two orientations")


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1] / "dist"
    handler = partial(SimpleHTTPRequestHandler, directory=str(root))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server, sync_playwright() as pw:
        Thread(target=server.serve_forever, daemon=True).start()
        engine = sys.argv[1] if len(sys.argv) > 1 else "chromium"
        browser = getattr(pw, engine).launch(
            executable_path=os.getenv("CHROMIUM_PATH") if engine == "chromium" else os.getenv("WEBKIT_PATH"))
        run(browser, f"http://127.0.0.1:{server.server_port}/spike-size.html")
        browser.close()
        server.shutdown()
