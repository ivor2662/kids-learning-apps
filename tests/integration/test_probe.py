"""環境探針在瀏覽器中的整合測試（2-0）。"""
import json
from conftest import file_url, preload, url_of, ROOT

SECRETS = {
    "guoyu-nanyi3:115-1:g1": json.dumps({"stars": 3, "sentences": [{"t": "SECRET-Hannah-去公園"}]}, ensure_ascii=False),
    "ziran-kh3:unit": "SECRET-unit-value",
    "kz:theme": "dark",
    "l10v2-best-choose": "SECRET-9/10",
    "other-artifact-key": "SECRET-OTHER",
}

def _preload(page, url, kv):
    preload(page, url, kv)

def test_probe_loads_without_errors_and_report_has_no_values(page_factory):
    page = page_factory()
    _preload(page, file_url("probe/env-probe-A.html"), SECRETS)
    page.click("#btnReport")
    text = page.inner_text("#report")
    assert "【環境探針報告】探針 A" in text
    assert "guoyu-nanyi3:115-1:g1" in text            # 列出 App key 名稱
    assert "other-artifact-key" not in text           # 其他 key 只計數
    for v in SECRETS.values():
        assert v not in text, v                       # T-ENV-04：不含任何值
    assert page._kla_errors == []

def test_probe_does_not_modify_existing_keys(page_factory):
    page = page_factory()
    _preload(page, file_url("probe/env-probe-A.html"), SECRETS)
    page.click("#btnReport")
    after = page.evaluate("() => { const o = {}; for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); o[k] = localStorage.getItem(k); } return o; }")
    for k, v in SECRETS.items():
        assert after[k] == v
    added = set(after) - set(SECRETS)
    assert added == {"kla:probe:A", "kla:probe:A:visits"}, added

def test_probe_visits_persist_across_reload(page_factory):
    page = page_factory()
    page.goto(file_url("probe/env-probe-A.html"))
    page.reload(); page.reload()
    visits = page.evaluate("() => JSON.parse(localStorage.getItem('kla:probe:A:visits'))")
    assert len(visits) == 3

def test_probe_A_and_B_markers(page_factory):
    # 本機伺服器下 A、B 同一 origin，模擬 H2：B 應看到 A 的標記
    page = page_factory()
    page.goto(file_url("probe/env-probe-A.html"))
    page.goto(file_url("probe/env-probe-B.html"))
    page.click("#btnReport")
    assert "看得到另一個探針的標記：是" in page.inner_text("#report")

def test_probe_dialogs_by_return_value(page_factory):
    page = page_factory()
    page.goto(file_url("probe/env-probe-A.html"))
    # confirm：按確定 → 可用
    page.once("dialog", lambda d: d.accept())
    page.click("[data-dlg=confirm]")
    assert page.inner_text("[data-out=confirm]") == "可用"
    # prompt：輸入 ok7 → 可用
    page.once("dialog", lambda d: d.accept("ok7"))
    page.click("[data-dlg=prompt]")
    assert page.inner_text("[data-out=prompt]") == "可用"
    # confirm：取消 → 詢問家長；回答沒看到 → 被封鎖
    page.once("dialog", lambda d: d.dismiss())
    page.click("[data-dlg=confirm]")
    assert page.inner_text("[data-out=confirm]") == "請回答下方問題"
    page.click("[data-ans='confirm:notSeen']")
    assert page.inner_text("[data-out=confirm]") == "被封鎖"
    # alert：只依家長回答
    page.once("dialog", lambda d: d.accept())
    page.click("[data-dlg=alert]")
    page.click("[data-ans='alert:seen']")
    assert page.inner_text("[data-out=alert]") == "可用"
    page.click("#btnReport")
    rep = page.inner_text("#report")
    assert "confirm：blocked" in rep and "prompt：available" in rep and "alert：available" in rep
    assert page._kla_errors == []

def test_probe_in_sandboxed_iframe_without_modals(page_factory):
    """模擬 Claude App 可能的嵌入方式：sandbox 沒有 allow-modals。對話框會被封鎖，探針不得當掉。"""
    probe = (file_url("probe/env-probe-A.html"))
    host = ROOT / "test-output" / "probe-host.html"
    host.parent.mkdir(exist_ok=True)
    host.write_text(f'<!DOCTYPE html><iframe id="f" src="{probe}" sandbox="allow-scripts allow-same-origin" style="width:800px;height:1000px"></iframe>', encoding="utf-8")
    page = page_factory()
    page.goto(url_of(host))
    frame = page.frame_locator("#f")
    frame.locator("[data-dlg=confirm]").click()
    assert frame.locator("[data-out=confirm]").inner_text() == "請回答下方問題"
    frame.locator("[data-ans='confirm:notSeen']").click()
    assert frame.locator("[data-out=confirm]").inner_text() == "被封鎖"
    frame.locator("#btnReport").click()
    assert "在最上層視窗：否（在 iframe 中）" in frame.locator("#report").inner_text()
    # WebKit（iPad 的瀏覽器核心）不丟例外，而是回傳 false 並在主控台警告。
    # 這正是探針不能只看例外或時間、必須問家長的原因；只允許這一則已知警告。
    known = "Use of window.confirm is not allowed in a sandboxed frame"
    assert [e for e in page._kla_errors if known not in e] == []

def test_probe_capability_download_absent_outside_claude(page_factory):
    """不在 Claude 頁面中時，沒有 claude.use：探針要明確記錄，不能當掉"""
    page = page_factory()
    page.goto(file_url("probe/env-probe-A.html"))
    page.click("#btnCapSave")
    assert "沒有 claude.use" in page.inner_text("#capOut")
    page.click("#btnReport")
    assert "Claude 存檔能力：此環境沒有 claude.use" in page.inner_text("#report")
    assert page._kla_errors == []

def test_probe_capability_download_with_stub(page_factory):
    """模擬 Claude 提供 downloads 能力：成功與家長拒絕兩種結果都要正確記錄"""
    page = page_factory()
    page.context.add_init_script("""window.__kla_mode = 'ok'; window.claude = { use: (n) => Promise.resolve(n === 'downloads' ? { save: (r) => window.__kla_mode === 'ok' ? Promise.resolve({ status: 'saved' }) : Promise.reject({ code: 'declined', message: 'x' }) } : null) };""")
    page.goto(file_url("probe/env-probe-A.html"))
    page.click("#btnCapSave")
    page.wait_for_function("() => document.getElementById('capOut').textContent.startsWith('成功')")
    assert page.inner_text("#capOut") == "成功：saved"
    page.evaluate("() => window.__kla_mode = 'declined'")
    page.click("#btnCapSave")
    page.wait_for_function("() => document.getElementById('capOut').textContent.startsWith('失敗')")
    assert page.inner_text("#capOut") == "失敗：declined"
