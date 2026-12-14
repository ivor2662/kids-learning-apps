"""每份 Fixture 注入現行 App（與 9dcf568 相同）後，App 能開啟、選孩子、進家長檢視，沒有 JS 錯誤。
目的：確認 Fixture 是現行程式讀得懂的真實格式（壞資料的 Fixture 也不能讓 App 當掉）。"""
import json, pathlib, pytest
from conftest import file_url, preload

FX = sorted((pathlib.Path(__file__).resolve().parents[1] / "fixtures").glob("F-*.json"))
APPS = ["guoyu-nanyi3.html", "ziran-kh3.html", "shehui-kh3.html"]

def _open_parent(page):
    box = page.locator("#parentBtn").bounding_box()
    page.mouse.move(box["x"] + 8, box["y"] + 8); page.mouse.down(); page.wait_for_timeout(2200); page.mouse.up()

@pytest.mark.parametrize("fx", FX, ids=[f.stem for f in FX])
def test_fixture_loads_in_current_apps(page_factory, fx):
    keys = json.loads(fx.read_text(encoding="utf-8"))["keys"]
    for app in APPS:
        page = page_factory(has_touch=True)       # 每個 App 用新的 context，Fixture 在頁面腳本前寫入
        page.on("dialog", lambda d: d.dismiss())
        preload(page, file_url(app), keys)
        page.click("[data-kid=g3]")
        _open_parent(page)
        assert page.locator("#scrParent").is_visible(), app
        page.locator("#scrParent [data-home]").first.click()
        assert page._kla_errors == [], (app, page._kla_errors)
