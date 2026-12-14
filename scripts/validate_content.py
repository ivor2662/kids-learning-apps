#!/usr/bin/env python3
"""L2 教材與規格檢查（TEST_STRATEGY §1.1）。2-0 先提供以下檢查，2-2 再擴充：

  T-ID-05      題目 ID 對照表：用 apps/ 的 DATA 重新計算 328 筆 ID 與指紋
  T-SCHEMA-01  DATA_MIGRATION_SPEC 的 JSON 範例可解析；Record 範例與欄位表一致；計數器三處同名
  T-SCHEMA-02  日誌、failure、mig 範例通過 docs/schema/*.v2.schema.json
  T-SCHEMA-03  failure 欄位組合的正反例；日誌語意驗證 J-1～J-7 的正反例
  DOC-XREF     測試編號、Fixture、不變量、章節引用、待確認表、工時加總的跨文件一致性

用法：python3 scripts/validate_content.py        （全部）
      python3 scripts/validate_content.py T-ID-05 （指定項目）
需要：python 套件 jsonschema；node（用來讀取樣板中的 DATA）
"""
import copy, hashlib, json, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
RESULTS = []

def check(cid):
    def deco(fn):
        fn.cid = cid
        return fn
    return deco

def doc(name):
    return (DOCS / name).read_text(encoding="utf-8")

def json_blocks(text):
    return [json.loads(m) for m in re.findall(r"```json\n(.*?)```", text, re.S)]

# ---------------------------------------------------------------- T-ID-05
EXTRACT_JS = r"""
const fs = require('fs');
function grab(f){ const s = fs.readFileSync(f,'utf8'); const i = s.indexOf('var DATA = {'); let d = 0, j = i + 'var DATA = '.length;
  for (let k = j; k < s.length; k++){ if (s[k] === '{') d++; else if (s[k] === '}'){ d--; if (d === 0) return eval('(' + s.slice(j, k + 1) + ')'); } } }
const out = {}; for (const a of ['guoyu','ziran','shehui']) out[a] = grab(process.argv[1] + '/apps/' + a + '/app.template.html');
process.stdout.write(JSON.stringify(out));
"""

@check("T-ID-05")
def t_id_05():
    data = json.loads(subprocess.run(["node", "-e", EXTRACT_JS, str(ROOT)], capture_output=True, text=True, check=True).stdout)
    M = json.loads(doc("migration/item-id-map-115-1.json"))
    h = lambda s: hashlib.sha256(s.encode()).hexdigest()[:12]
    errs, n = [], 0
    cid = {"ziran": "ziran/kx3a-115", "shehui": "shehui/kx3a-115"}
    for app in ("ziran", "shehui"):
        seen = set()
        for U in data[app]["115-1"]["units"]:
            for i, c in enumerate(U["cards"]):
                k = f"c{U['n']}-{i}"; e = M[app].get(k); n += 1; seen.add(k)
                if not e or e["newId"] != f"{cid[app]}/u{U['n']}/c{i+1:02d}" or e["fingerprint"] != h(c[0] + "|" + c[1]):
                    errs.append(f"{app} {k}")
            for i, m in enumerate(U["match"]):
                k = f"m{U['n']}-{i}"; e = M[app].get(k); n += 1; seen.add(k)
                if not e or e["newId"] != f"{cid[app]}/u{U['n']}/m{i+1:02d}" or e["fingerprint"] != h(m["p"] + "|" + m["q"] + "|" + m["a"]):
                    errs.append(f"{app} {k}")
        if set(M[app]) - seen:
            errs.append(f"{app} 對照表多出 {sorted(set(M[app]) - seen)}")
    g = data["guoyu"]["115-1"]
    for c_id, lessons in (("guoyu/ny3a-115", g["lessons"]), ("guoyu/kx1a-115", g["g1"]["lessons"])):
        seen = set()
        for L in lessons:
            for line in L["chars"]:
                p = line.split("|"); e = M["guoyu"][c_id].get(p[0]); n += 1; seen.add(p[0])
                if not e or e["newId"] != f"{c_id}/{p[0]}" or e["fingerprint"] != h(p[0] + "|" + p[1]) or e["lesson"] != L["n"]:
                    errs.append(f"{c_id} {p[0]}")
        if set(M["guoyu"][c_id]) - seen:
            errs.append(f"{c_id} 對照表多出")
    ids = [e["newId"] for a in ("ziran", "shehui") for e in M[a].values()] + [e["newId"] for c in M["guoyu"].values() for e in c.values()]
    if len(ids) != len(set(ids)):
        errs.append("ID 重複")
    if n != 328:
        errs.append(f"題目數 {n}，預期 328")
    return errs, f"{n} 筆重新計算"

# ---------------------------------------------------------------- T-SCHEMA-01
@check("T-SCHEMA-01")
def t_schema_01():
    dms = doc("DATA_MIGRATION_SPEC.md")
    errs = []
    try:
        B = json_blocks(dms) + json_blocks(doc("TEST_STRATEGY.md"))
    except Exception as e:
        return [f"JSON 範例無法解析：{e}"], ""
    rec = [b for b in B if isinstance(b, dict) and b.get("schemaVersion") == 2 and "items" in b][0]
    log = [b for b in B if isinstance(b, dict) and "act" in b and "counts" in b][0]
    sec24 = dms.split("### 2.4")[1].split("### 2.5")[0]
    C = re.findall(r"^\| `(\w+Count)` \|", sec24, re.M)
    for where, obj in [("totals", rec["totals"]["counters"]), ("log", log["counts"])] + [(k, v["counters"]) for k, v in rec["items"].items()]:
        if list(obj) != C:
            errs.append(f"計數器不一致：{where}")
    sec27 = dms.split("### 2.7")[1].split("#### 舊口徑")[0]
    def fields(title):
        t = sec27.split(title)[1]
        t = t.split("\n\n**")[0] if "\n\n**" in t else t
        return {x for r in re.findall(r"^\| `([^`]+)`(?:、`([^`]+)`)? \|", t, re.M) for x in r if x}
    if fields("**頂層欄位**") != set(rec): errs.append("Record 頂層欄位與表不一致")
    if fields("**totals**") != set(rec["totals"]): errs.append("totals 欄位與表不一致")
    for k, v in rec["items"].items():
        if fields("**items 每一題**") != set(v): errs.append(f"item 欄位與表不一致：{k}")
    return errs, f"{len(B)} 個 JSON 範例、{len(C)} 個計數器"

# ---------------------------------------------------------------- T-SCHEMA-02 / 03
LEG = {"guoyu": "guoyu-nanyi3", "ziran": "ziran-kh3", "shehui": "shehui-kh3"}

def key_class(k, app):
    if k.startswith(LEG[app] + ":") or re.match(rf"^kla:v2:(rec:{app}:|ui:{app}$|mig:{app}$|backup:{app}$)", k): return "own"
    if k == "kla:v2:registry": return "registry"
    if k == "kla:v2:prefs" or k.startswith("kz:") or (app == "guoyu" and re.match(r"^l10(v2)?-", k)): return "shared"
    return None

def journal_semantic(j, app):
    """DATA_MIGRATION_SPEC §4.5 的 J-1～J-7（2-1 時在 storage.js 正式實作，這裡是規格的參考實作）"""
    e = set(); keys = set(j["entries"]); order = j["order"]; op = j["op"]
    if set(order) != keys: e.add("J-1")
    if len(order) != len(keys) or len(set(order)) != len(order): e.add("J-2")
    last = order[-1] if order else None; le = j["entries"].get(last, {})
    if op in ("migrate", "correct", "rollback") and not (last == f"kla:v2:mig:{app}" and le.get("afterSha256")): e.add("J-3")
    if op in ("fullRestore", "merge") and not (last == f"kla:v2:backup:{app}" and le.get("afterSha256")): e.add("J-3")
    if op in ("reset", "cleanupV1") and not (last in keys and le.get("afterSha256") is None): e.add("J-3")
    if any(key_class(k, app) is None for k in keys): e.add("J-4")
    for k, v in j["entries"].items():
        if ("registryAdds" in v) != (k == "kla:v2:registry"): e.add("J-5")
    if op in ("reset", "cleanupV1") and any(v["afterSha256"] is not None for v in j["entries"].values()): e.add("J-6")
    if op == "cleanupV1" and any(not k.startswith(LEG[app] + ":") for k in keys): e.add("J-6")
    if j["applied"] > len(keys) or (j["phase"] == "committed" and j["applied"] != len(keys)): e.add("J-7")
    return sorted(e)

def _schemas():
    import jsonschema
    S = {k: json.loads(doc(f"schema/{k}.v2.schema.json")) for k in ("journal", "failure", "mig")}
    for v in S.values():
        jsonschema.Draft202012Validator.check_schema(v)
    return {k: jsonschema.Draft202012Validator(v) for k, v in S.items()}

def _examples():
    B = json_blocks(doc("DATA_MIGRATION_SPEC.md"))
    jn = [b for b in B if isinstance(b, dict) and b.get("journalVersion") == 1][0]
    fl = [b for b in B if isinstance(b, dict) and b.get("appId") and isinstance(b.get("records"), list) and b["records"] and "stage" in b["records"][0]][0]
    mg = [b for b in B if isinstance(b, dict) and b.get("state") == "committed"][0]
    return jn, fl, mg

@check("T-SCHEMA-02")
def t_schema_02():
    V = _schemas(); jn, fl, mg = _examples(); errs = []
    for name, v, o in (("日誌", V["journal"], jn), ("failure", V["failure"], fl), ("mig", V["mig"], mg)):
        es = list(v.iter_errors(o))
        if es: errs.append(f"{name} 範例未通過：{es[0].message}")
    if journal_semantic(jn, "ziran"): errs.append("日誌範例未通過語意驗證")
    neg = [("日誌 entries 含 failure key", V["journal"], lambda x: (x["entries"].__setitem__("kla:v2:failure:ziran", {"before": None, "afterSha256": None}))),
           ("mig state = failed", V["mig"], lambda x: x.__setitem__("state", "failed")),
           ("mig 含 lastFailure", V["mig"], lambda x: x.__setitem__("lastFailure", {}))]
    for name, v, mut in neg:
        x = copy.deepcopy(jn if v is V["journal"] else mg); mut(x)
        if v.is_valid(x): errs.append(f"反例未被拒絕：{name}")
    return errs, "3 份 schema、3 個範例、3 個反例"

@check("T-SCHEMA-03")
def t_schema_03():
    V = _schemas(); jn, fl, _ = _examples(); errs = []; base = fl["records"][0]
    def ok(p):
        r = dict(base); r.update(p)
        return V["failure"].is_valid({"schemaVersion": 1, "appId": "ziran", "records": [r]})
    neg = {
        "registryMerge + transaction": {"op": "registryMerge"},
        "fullRestore + sharedWrite": {"stage": "sharedWrite", "result": "notStarted", "cause": "writeFailed"},
        "非 migrate 填 confirmedAt": {"confirmedAt": "2026-12-20T19:01:58+08:00"},
        "journal 階段計數不為 0": {"stage": "journal", "result": "notStarted", "cause": "writeFailed", "appliedCount": 2},
        "invariantFailed 搭配非 migrate": {"stage": "prepare", "result": "notStarted", "cause": "invariantFailed", "entryCount": 0, "appliedCount": 0},
        "unknown + rolledBack": {"op": "unknown"},
        "transaction + notStarted": {"result": "notStarted"},
        "journalUnreadable + 已知 op": {"result": "journalUnreadable", "cause": "journalParseError", "entryCount": 0, "appliedCount": 0},
        "journalUnreadable + 非 parse cause": {"op": "unknown", "result": "journalUnreadable", "cause": "interrupted", "entryCount": 0, "appliedCount": 0},
        "journalUnreadable 計數不為 0": {"op": "unknown", "result": "journalUnreadable", "cause": "journalParseError"},
        "journalInvalid + interrupted": {"result": "journalInvalid", "cause": "interrupted"},
        "unknown + journalInvalid + semantic": {"op": "unknown", "result": "journalInvalid", "cause": "journalSemanticInvalid"},
        "rolledBack + journalSchemaInvalid": {"cause": "journalSchemaInvalid"},
    }
    pos = {
        "migrate 填 confirmedAt": {"op": "migrate", "confirmedAt": "2026-12-20T19:01:58+08:00"},
        "registryMerge + sharedWrite": {"op": "registryMerge", "stage": "sharedWrite", "result": "notStarted", "cause": "verifyFailed", "conflicts": ["registryChangedByOther"]},
        "unknown + journalUnreadable + parse": {"op": "unknown", "result": "journalUnreadable", "cause": "journalParseError", "entryCount": 0, "appliedCount": 0},
        "unknown + journalInvalid + schema": {"op": "unknown", "result": "journalInvalid", "cause": "journalSchemaInvalid"},
        "fullRestore + journalInvalid + schema": {"result": "journalInvalid", "cause": "journalSchemaInvalid"},
        "migrate + journalInvalid + semantic": {"op": "migrate", "result": "journalInvalid", "cause": "journalSemanticInvalid"},
    }
    for n, p in neg.items():
        if ok(p): errs.append(f"failure 反例未被拒絕：{n}")
    for n, p in pos.items():
        if not ok(p): errs.append(f"failure 正例未通過：{n}")
    # 日誌語意 J-1～J-7 的反例（其中多數能通過 JSON Schema，證明需要執行時驗證）
    def jneg(mut):
        x = copy.deepcopy(jn); mut(x)
        return journal_semantic(x, "ziran") or (not V["journal"].is_valid(x))
    def reset_with_write(x):
        x["op"] = "reset"; x["entries"] = {"kla:v2:rec:ziran:115-1:kid_c9ucty": {"before": "{}", "afterSha256": "5" * 64}}; x["order"] = list(x["entries"]); x["applied"] = 0
    jcases = {
        "order 少一個": lambda x: x["order"].pop(1),
        "order 多一個不存在的 key": lambda x: x["order"].insert(0, "ziran-kh3:115-1:g9"),
        "order 有重複": lambda x: x["order"].insert(0, x["order"][0]),
        "最後一個 entry 不符": lambda x: (x["order"].remove("kla:v2:backup:ziran"), x["order"].insert(0, "kla:v2:backup:ziran")),
        "其他 App 的 key": lambda x: (x["entries"].__setitem__("guoyu-nanyi3:115-1:g1", {"before": None, "afterSha256": None}), x["order"].insert(0, "guoyu-nanyi3:115-1:g1")),
        "非 registry 有 registryAdds": lambda x: x["entries"]["kla:v2:mig:ziran"].__setitem__("registryAdds", []),
        "reset 含寫入": reset_with_write,
        "applied 超過": lambda x: x.__setitem__("applied", 99),
    }
    for n, mut in jcases.items():
        if not jneg(mut): errs.append(f"日誌反例未被拒絕：{n}")
    return errs, f"failure 反例 {len(neg)}、正例 {len(pos)}；日誌反例 {len(jcases)}"

# ---------------------------------------------------------------- DOC-XREF
@check("DOC-XREF")
def doc_xref():
    names = ["PHASE2_PLAN.md", "DATA_MIGRATION_SPEC.md", "TEST_STRATEGY.md", "PHASE2_REVIEW_RESPONSE.md"]
    D = {n: doc(n) for n in names}; errs = []
    ts, dms, plan = D["TEST_STRATEGY.md"], D["DATA_MIGRATION_SPEC.md"], D["PHASE2_PLAN.md"]
    defined = set(re.findall(r"^\| (T-[A-Z]+-\d+) \|", ts, re.M))
    def expand(t):
        out = set()
        for m in re.finditer(r"(T-[A-Z]+)-(\d+)(?:～(\d+))?", t):
            a = int(m.group(2)); b = int(m.group(3) or a)
            out |= {f"{m.group(1)}-{i:02d}" for i in range(a, b + 1)}
        return out
    for n, s in D.items():
        miss = expand(s) - defined
        if miss: errs.append(f"{n} 引用未定義的測試：{sorted(miss)[:5]}")
    fdef = set(re.findall(r"^\| (F-\d+) \|", ts, re.M))
    for n, s in D.items():
        for m in re.finditer(r"F-(\d+)(?:～F-(\d+))?", s):
            for i in range(int(m.group(1)), int(m.group(2) or m.group(1)) + 1):
                if f"F-{i:02d}" not in fdef: errs.append(f"{n} 引用未定義的 Fixture F-{i:02d}")
    if set(re.findall(r"^\| I-(\d+) \|", dms, re.M)) != {str(i) for i in range(1, 11)}: errs.append("不變量定義不是 I-1～I-10")
    heads = set(re.findall(r"^#{2,4} (\d+(?:\.\d+)?)[. ]", dms, re.M))
    for n, s in D.items():
        for m in re.finditer(r"(?:DATA_MIGRATION_SPEC|DMS) ?§(\d+(?:\.\d+)?)", s):
            if m.group(1) not in heads: errs.append(f"{n} 引用不存在的 DMS §{m.group(1)}")
    a = dms.split("## 11. 待確認事項")[1].strip(); b = plan.split("## 10. 待確認事項")[1].strip()
    if a != b: errs.append("DMS §11 與 PLAN §10 的待確認表不同")
    # 工時：DMS §10 ＋ TS §7 ＋ 2-1 開發 ＋ 2-3 ＝ PLAN 合計
    num = lambda s: [float(x) for x in s.split("–")]
    dms_h = num(re.search(r"\*\*合計\*\* \| \*\*([\d.–]+)\*\*", dms.split("## 10. 預估工時")[1]).group(1))
    ts_h = num(re.search(r"\*\*合計\*\* \| \*\*([\d.–]+)\*\*", ts.split("## 7. 預估工時")[1]).group(1))
    sec4 = plan.split("## 4. 批次 2-1")[1].split("## 5.")[0]
    dev21 = sum(float(x) for x in re.findall(r"^\| (?:`storage\.js`|三個 App 的備份還原 UI|頁面內確認視窗)[^|]*\| ([\d.]+) \|", sec4, re.M))
    total = num(re.search(r"\| \| \*\*合計\*\* \| \| \| \*\*([\d.–]+)\*\* \|", plan).group(1))
    calc = [dms_h[0] + ts_h[0] + dev21 + 0.75, dms_h[-1] + ts_h[0] + dev21 + 0.75]
    if [round(x, 2) for x in calc] != [round(x, 2) for x in (total if len(total) == 2 else total * 2)]:
        errs.append(f"工時加總不一致：計算 {calc}，PLAN {total}")
    return errs, f"{len(defined)} 個測試、{len(fdef)} 個 Fixture"

CHECKS = [t_id_05, t_schema_01, t_schema_02, t_schema_03, doc_xref]

def main(argv):
    want = set(argv[1:])
    failed = 0
    for fn in CHECKS:
        if want and fn.cid not in want:
            continue
        try:
            errs, info = fn()
        except Exception as e:
            errs, info = [f"例外：{type(e).__name__}: {e}"], ""
        RESULTS.append((fn.cid, errs, info))
        print(("✓ " if not errs else "✗ ") + fn.cid + (f"（{info}）" if info else ""))
        for e in errs:
            print("    " + e)
        failed += bool(errs)
    return 1 if failed else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv))
