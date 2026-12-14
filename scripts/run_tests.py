#!/usr/bin/env python3
"""測試執行器（TEST_STRATEGY §1.1、§1.5）。依序執行並輸出 test-output/report.md：

  build   scripts/build.py、scripts/build_probe.py
  L1      node --test tests/unit/*.test.mjs；pytest tests/test_*.py
  L2      scripts/validate_content.py
  L3      pytest tests/integration（瀏覽器；KLA_ENGINE=chromium 或 webkit）
          T-REG 回歸、Fixture 載入、探針

用法：
  python3 scripts/run_tests.py            全部
  python3 scripts/run_tests.py --fast     略過較慢的 T-REG 回歸與 Fixture 載入
  KLA_ENGINE=webkit python3 scripts/run_tests.py   （CI 用）
以案例的通過數為準，不計算涵蓋率百分比。
"""
import datetime, os, pathlib, re, subprocess, sys, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "test-output"
ENGINE = os.environ.get("KLA_ENGINE", "chromium")

def run(name, cmd, env=None):
    t = time.time()
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, env={**os.environ, **(env or {})})
    return {"name": name, "cmd": " ".join(cmd), "ok": r.returncode == 0, "sec": round(time.time() - t, 1), "out": (r.stdout + r.stderr)}

def counts(step):
    o = step["out"]
    m = re.search(r"# pass (\d+)\s*\n# fail (\d+)", o)
    if m: return int(m.group(1)), int(m.group(2))
    p = re.search(r"(\d+) passed", o); f = re.search(r"(\d+) failed", o); e = re.search(r"(\d+) error", o)
    if p or f: return int(p.group(1) if p else 0), int(f.group(1) if f else 0) + int(e.group(1) if e else 0)
    ok = len(re.findall(r"^✓ ", o, re.M)); bad = len(re.findall(r"^✗ ", o, re.M))
    return ok, bad

def git(*a):
    try: return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    except Exception: return "?"

def main():
    fast = "--fast" in sys.argv
    OUT.mkdir(exist_ok=True)
    steps = [
        run("build：App", [sys.executable, "scripts/build.py"]),
        run("build：環境探針", [sys.executable, "scripts/build_probe.py"]),
        run("L1：node 單元測試", ["node", "--test"] + sorted(str(p.relative_to(ROOT)) for p in (ROOT / "tests" / "unit").glob("*.test.mjs"))),
        run("L1：Fixture 格式", [sys.executable, "-m", "pytest", "-q", "tests/test_fixtures_format.py"]),
        run("L2：教材與規格檢查", [sys.executable, "scripts/validate_content.py"]),
        run(f"L3（{ENGINE}）：環境探針", [sys.executable, "-m", "pytest", "-q", "tests/integration/test_probe.py"], {"KLA_ENGINE": ENGINE}),
    ]
    if not fast:
        steps.append(run(f"L3（{ENGINE}）：Fixture 載入現行 App", [sys.executable, "-m", "pytest", "-q", "tests/integration/test_fixtures_load.py"], {"KLA_ENGINE": ENGINE}))
        steps.append(run(f"L3（{ENGINE}）：T-REG 回歸（vs 9dcf568）", [sys.executable, "-m", "pytest", "-q", "-rs", "-s", "tests/integration/test_regression.py"], {"KLA_ENGINE": ENGINE}))
    total_ok = total_bad = 0
    lines = [f"# 測試報告", "", f"- 時間：{datetime.datetime.now().astimezone().isoformat(timespec='seconds')}",
             f"- commit：{git('rev-parse', '--short', 'HEAD')}{'（工作目錄有未提交的變更）' if git('status', '--porcelain') else ''}",
             f"- 引擎：{ENGINE}{'（--fast）' if fast else ''}", "", "| 步驟 | 結果 | 通過 | 失敗 | 略過 | 秒 |", "| --- | --- | --- | --- | --- | --- |"]
    for s in steps:
        ok, bad = counts(s)
        if s["name"].startswith("build"): ok, bad = (1, 0) if s["ok"] else (0, 1)
        total_ok += ok; total_bad += bad
        sk = re.search(r"(\d+) skipped", s["out"]); sk = int(sk.group(1)) if sk else 0
        lines.append(f"| {s['name']} | {'✓' if s['ok'] else '✗'} | {ok} | {bad} | {sk} | {s['sec']} |")
        print(("✓ " if s["ok"] else "✗ ") + s["name"] + f"（{ok} 通過，{bad} 失敗" + (f"，{sk} 略過" if sk else "") + f"，{s['sec']} 秒）")
        if sk:
            for m in re.findall(r"SKIPPED \[\d+\] [^:]+:\d+: (.+)", s["out"]):
                print("    略過原因：" + m)
    lines += ["", f"**合計：{total_ok} 通過，{total_bad} 失敗**", ""]
    for s in steps:
        if not s["ok"]:
            lines += [f"## 失敗：{s['name']}", "", "```", s["out"][-4000:], "```", ""]
    reg = OUT / "regression"
    if reg.exists() and any(reg.rglob("*.png")):
        lines += ["## 畫面差異三聯圖（基準｜新版｜差異）", ""] + [f"- {p.relative_to(ROOT)}" for p in sorted(reg.rglob("*.png"))]
    (OUT / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    for st in steps:                     # 失敗時把細節印到標準輸出，CI 的執行紀錄就看得到
        if not st["ok"]:
            print(f"\n===== 失敗：{st['name']} =====\n" + st["out"][-6000:])
    print(f"\n合計：{total_ok} 通過，{total_bad} 失敗 → test-output/report.md")
    return 0 if all(s["ok"] for s in steps) else 1

if __name__ == "__main__":
    sys.exit(main())
