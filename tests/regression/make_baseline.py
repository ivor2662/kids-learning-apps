"""產生 tests/baseline/<engine>/reg-9dcf568.json：commit 9dcf568 的 DOM 快照、版面量測、分區清單。
用法：python3 tests/regression/make_baseline.py [--png]（--png 另存區域截圖到 test-output/baseline-png/ 供人工檢視）"""
import json, os, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "fixtures" / "scripts"))
from capture import capture, summarize, landscape_write
from base_build import build_base, BASE_COMMIT, ROOT
from playwright.sync_api import sync_playwright

def main():
    engine = os.environ.get("KLA_ENGINE", "chromium")
    dist = build_base()
    png = ROOT / "test-output" / "baseline-png" if "--png" in sys.argv else None
    with sync_playwright() as p:
        b = getattr(p, engine).launch()
        res = capture(dist, b, png)
        lw = landscape_write(dist, b)
        b.close()
    out = ROOT / "tests" / "baseline" / engine / f"reg-{BASE_COMMIT}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    data = {"_meta": {"commit": BASE_COMMIT, "engine": engine, "screens": len(res)}, "screens": summarize(res), "landscapeWrite": lw}
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"基準：{len(res)} 個畫面 → {out.relative_to(ROOT)}")

if __name__ == "__main__":
    main()
