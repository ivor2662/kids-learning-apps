"""Local HTTP test of scoped offline cache, failed install and update."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from threading import Thread

from playwright.sync_api import sync_playwright


def publish(path, content):
    # HTTP Last-Modified has one-second resolution. Distinguish rapid fixture releases.
    stamp = int(path.stat().st_mtime) + 2
    path.write_text(content)
    os.utime(path, (stamp, stamp))


def run(browser, root, base):
    context = browser.new_context()
    page = context.new_page()
    page.set_default_timeout(10000)
    page.goto(base + "spike-size.html")
    page.wait_for_function("!!navigator.serviceWorker.controller")
    page.evaluate("caches.open('unrelated').then(() => true)")
    page.goto(base + "spike-tools.html")
    for key in "aab":
        page.click(f'[data-st="{key}"]')
    counts = """() => ['a','b'].map(k =>
      JSON.parse(localStorage.getItem('klv2spike:p:kid-'+k+':115-1')).count)"""
    assert page.evaluate(counts) == [2, 1]
    worker = root / "sw.js"
    old = worker.read_text()
    publish(worker, old.replace('["spike-size.html"', '["absent.html"').replace('prefix + "', 'prefix + "bad'))
    page.evaluate("""async () => {
      const reg = await navigator.serviceWorker.ready;
      const failed = new Promise(resolve => reg.onupdatefound = () => {
        const w = reg.installing;
        w.onstatechange = () => { if (w.state === 'redundant') resolve(true); };
      });
      await reg.update();
      return Promise.race([failed, new Promise((_,reject)=>setTimeout(()=>reject(Error('install timeout')),8000))]);
    }""")
    context.set_offline(True)
    page.close()
    page = context.new_page()
    page.set_default_timeout(10000)
    for name in ["size", "tools"]:
        page.goto(base + f"spike-{name}.html")
        page.wait_for_selector("#btnCopy")
    assert page.evaluate(counts) == [2, 1]
    print("PASS offline cold page navigation after failed update")
    html = root / "spike-tools.html"
    publish(html, html.read_text().replace("<title>", "<title>NEW "))
    publish(worker, old.replace('prefix + "', 'prefix + "next'))
    context.set_offline(False)
    page.evaluate("navigator.serviceWorker.ready.then(r=>r.update()).then(()=>true)")
    page.wait_for_function("async () => !!(await navigator.serviceWorker.ready).waiting")
    assert not page.title().startswith("NEW ")
    page.close()
    page = context.new_page()
    page.goto(base + "spike-tools.html")
    page.wait_for_function("""async () => {
      const keys = (await caches.keys()).filter(k => k.startsWith('klv2-spike:'));
      const reg = await navigator.serviceWorker.ready;
      return keys.length === 1 && keys[0].includes(':next') &&
             reg.active?.state === 'activated' && !reg.waiting;
    }""", timeout=10000)
    page.reload()
    assert page.title().startswith("NEW ")
    assert page.evaluate(counts) == [2, 1]
    assert page.evaluate("caches.has('unrelated')")
    print("PASS new version, both records and unrelated cache")
    context.close()


if __name__ == "__main__":
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        root = Path(tmp) / "project" / "spike"
        shutil.copytree(Path(__file__).resolve().parents[1] / "dist", root)
        handler = partial(SimpleHTTPRequestHandler, directory=tmp)
        with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
            Thread(target=server.serve_forever, daemon=True).start()
            browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
            run(browser, root, f"http://127.0.0.1:{server.server_port}/project/spike/")
            browser.close()
            server.shutdown()
