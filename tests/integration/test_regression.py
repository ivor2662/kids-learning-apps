"""T-REG-01～05：目前的建置結果 vs commit 9dcf568（TEST_STRATEGY §1.4）。
像素比對在同一次執行、同一個瀏覽器中，現場建置並擷取 9dcf568，避免不同環境的渲染差異造成誤報。"""
import io, json, pathlib, subprocess, sys, pytest
from conftest import ROOT, DIST, ENGINE

sys.path.insert(0, str(ROOT / "tests" / "regression")); sys.path.insert(0, str(ROOT / "tests" / "fixtures" / "scripts"))
from capture import capture, landscape_write
from base_build import build_base, BASE_COMMIT

OUT = ROOT / "test-output" / "regression"
ALLOWED = json.loads((ROOT / "tests" / "regression" / "allowed_changes.json").read_text(encoding="utf-8"))["allowed"]

@pytest.fixture(scope="module")
def captured(browser):
    base = capture(build_base(), browser)
    cur = capture(DIST, browser)
    return base, cur

def test_T_REG_01_smoke():
    r = subprocess.run([sys.executable, "scripts/smoke_test.py"], cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout[-2000:]

def test_T_REG_03_content_identical():
    js = (ROOT / "scripts" / "validate_content.py").read_text(encoding="utf-8").split('EXTRACT_JS = r"""')[1].split('"""')[0]
    def data(root):
        return subprocess.run(["node", "-e", js, str(root)], capture_output=True, text=True, check=True).stdout
    base_root = build_base().parent
    assert data(ROOT) == data(base_root), "教材 DATA 與 9dcf568 不同"

def test_T_REG_04_dom_text(captured):
    base, cur = captured
    assert set(cur) == set(base), f"畫面清單不同：{set(cur) ^ set(base)}"
    diffs = []
    for k in base:
        if cur[k]["dom"] != base[k]["dom"] and not ALLOWED.get(k):
            diffs.append(k)
    assert not diffs, f"DOM／文字不同的畫面：{diffs}"

def test_T_REG_04_matches_committed_snapshot(captured):
    """確認 9dcf568 現場擷取的 DOM 與提交在 repo 的快照相同（基準本身沒有漂移）"""
    f = ROOT / "tests" / "baseline" / ENGINE / f"reg-{BASE_COMMIT}.json"
    if not f.exists():
        pytest.skip(f"沒有 {ENGINE} 的 DOM 快照（本機無法安裝 {ENGINE}）；9dcf568 與新版的現場比對仍由 T-REG-02、04 執行")
    snap = json.loads(f.read_text(encoding="utf-8"))["screens"]
    base, _ = captured
    bad = [k for k in snap if base[k]["dom"] != snap[k]["dom"]]
    assert not bad, f"與 repo 中的快照不同：{bad}"

def test_T_REG_05_layout(captured, browser):
    base, cur = captured
    errs = []
    for k, v in cur.items():
        m = v["metrics"]
        if "cell" in m and abs(m["cell"]["w"] - m["cell"]["expected"]) > 1:
            errs.append(f"{k} 寫字格 {m['cell']} 不等於 min(92vw,62vh,520px)")
        if not m["kaiLoaded"]:
            errs.append(f"{k} 字型沒有載入 KaiSub")
        if m["overflowX"]:
            errs.append(f"{k} 有元素超出視窗寬度")
        bt = {t["id"]: t for t in base[k]["metrics"]["targets"]}
        for t in m["targets"]:
            b = bt.get(t["id"])
            if b and (t["w"] < b["w"] or t["h"] < b["h"]):
                errs.append(f"{k} 按鈕 {t['id']} 變小：{b} → {t}")
    assert not errs, errs[:10]

def _pixels(png):
    from PIL import Image
    im = Image.open(io.BytesIO(png)).convert("RGBA")
    return im.size, im.tobytes(), im

def _triptych(key, name, a, b):
    from PIL import Image, ImageChops
    ia, ib = a.convert("RGB"), b.convert("RGB")
    w, h = max(ia.width, ib.width), max(ia.height, ib.height)
    da, db = Image.new("RGB", (w, h), "white"), Image.new("RGB", (w, h), "white")
    da.paste(ia); db.paste(ib)
    diff = ImageChops.difference(da, db).point(lambda x: 255 if x else 0)
    out = Image.new("RGB", (w * 3 + 20, h), "white")
    out.paste(da, (0, 0)); out.paste(db, (w + 10, 0)); out.paste(diff, (2 * w + 20, 0))
    f = OUT / key.replace("/", "__") / f"{name}.png"
    f.parent.mkdir(parents=True, exist_ok=True); out.save(f)
    return f

def test_T_REG_02_region_pixels(captured):
    """本批次沒有修改的區域，像素差異必須為 0；有差異就產生「基準｜新版｜差異」三聯圖，交給人工確認"""
    base, cur = captured
    diffs = []
    for k in base:
        if ALLOWED.get(k):
            continue
        rb, rc = base[k]["regions"], cur[k]["regions"]
        if set(rb) != set(rc):
            diffs.append(f"{k} 區域清單不同"); continue
        for name in rb:
            sa, pa, ia = _pixels(rb[name]); sb, pb, ib = _pixels(rc[name])
            if sa != sb or pa != pb:
                diffs.append(f"{k}/{name} → {_triptych(k, name, ia, ib).relative_to(ROOT)}")
    assert not diffs, diffs[:10]

def test_landscape_write_baseline_recorded(browser):
    """2-3 的起點：記錄橫向寫字畫面「看答案」是否超出視窗（目前預期會超出）"""
    lw = landscape_write(DIST, browser)
    for k, v in lw.items():
        print(k, "看答案底邊", v["peekBottom"], "視窗高", v["vh"])
    assert lw
