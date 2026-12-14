"""手工 Fixture（TEST_STRATEGY §1.2）：F-01、F-03～F-07、F-13、F-14。
用腳本產生而不是手打，確保可重現；字與題目 ID 取自 docs/migration/item-id-map-115-1.json，不憑印象。
值的格式依 commit 9dcf568 的程式（progKey、blankProg、第十課的 "對/總" 最高分格式）。"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[3]
FX = ROOT / "tests" / "fixtures"
MAP = json.loads((ROOT / "docs" / "migration" / "item-id-map-115-1.json").read_text(encoding="utf-8"))
NY3A = list(MAP["guoyu"]["guoyu/ny3a-115"])
KX1A = list(MAP["guoyu"]["guoyu/kx1a-115"])
ONLY_KX1A = [c for c in KX1A if c not in NY3A]
ONLY_NY3A = [c for c in NY3A if c not in KX1A]
BOTH = [c for c in KX1A if c in NY3A]          # 目前只有「蛙」

def prog_guoyu(chars, sentences=None, stars=0, rounds=0):
    answered = sum(v["r"] + v["w"] for v in chars.values())
    correct = sum(v["r"] for v in chars.values())
    return json.dumps({"stars": stars, "rounds": rounds, "answered": answered, "correct": correct,
                       "chars": chars, "sentences": sentences or []}, ensure_ascii=False, separators=(",", ":"))

def prog_items(items, stars=0, rounds=0):
    answered = sum(v["r"] + v["w"] for v in items.values())
    correct = sum(v["r"] for v in items.values())
    return json.dumps({"stars": stars, "rounds": rounds, "answered": answered, "correct": correct, "items": items},
                      ensure_ascii=False, separators=(",", ":"))

def st(r, w, peek=0):
    return {"r": r, "w": w, "peek": peek}

def write(fid, name, desc, keys, decisions=None, source="handmade"):
    fx = {"_meta": {"id": fid, "name": name, "source": source, "generator": "tests/fixtures/scripts/handmade.py", "description": desc},
          "keys": dict(sorted(keys.items()))}
    if decisions is not None:
        fx["decisions"] = decisions
    (FX / f"{fid}-{name}.json").write_text(json.dumps(fx, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return fid

PROPOSAL = lambda keys: {"enrollmentConfirmed": {"115-1": True},
                         "assign": {k: ("kid_p857a5" if k.endswith(":g1") else "kid_c9ucty") for k in keys if k.endswith((":115-1:g1", ":115-1:g3"))}}

def main():
    assert BOTH == ["蛙"], BOTH
    made = []
    made.append(write("F-01", "empty", "沒有任何 key：第一次使用", {}, {"enrollmentConfirmed": {"115-1": True}, "assign": {}}))

    g1 = {ONLY_KX1A[0]: st(2, 0), ONLY_KX1A[1]: st(1, 1, 1), ONLY_NY3A[0]: st(1, 2), ONLY_NY3A[1]: st(0, 1, 1), "蛙": st(1, 0)}
    g3 = {ONLY_NY3A[2]: st(3, 0), "蛙": st(0, 2, 1)}
    k = {"guoyu-nanyi3:115-1:g1": prog_guoyu(g1, stars=4, rounds=2), "guoyu-nanyi3:115-1:g3": prog_guoyu(g3, stars=3, rounds=1)}
    made.append(write("F-03", "guoyu-g1-mixed", "g1 同時有一上、三上的字與「蛙」（第一版國語 App 的情況）；g3 也有「蛙」", k, PROPOSAL(k)))

    k = {"guoyu-nanyi3:lesson": "10", "guoyu-nanyi3:115-1:g3": prog_guoyu({ONLY_NY3A[0]: st(1, 0)}, stars=1, rounds=1)}
    made.append(write("F-04", "legacy-lesson-key", "只有舊版殘留的 guoyu-nanyi3:lesson，沒有 per-kid 選課 key", k, PROPOSAL(k)))

    k = {"ziran-kh3:115-1:g3": '{"stars":3,"rounds":1,"answered":',        # 截斷的 JSON
         "shehui-kh3:115-1:g3": "null",
         "ziran-kh3:115-1:g1": '{"stars":0,"rounds":0,"answered":0,"correct":0}',   # 缺少 items
         "guoyu-nanyi3:115-1:g3": prog_guoyu({ONLY_NY3A[0]: st(1, 0)}, stars=1, rounds=1)}
    made.append(write("F-05", "corrupt", "壞掉的 JSON、null、缺少 items 欄位", k, PROPOSAL(k)))

    k = {"ziran-kh3:115-1:g3": prog_items({"c1-0": st(1, 0), "c9-0": st(2, 1), "m1-99": st(0, 1, 1)}, stars=1, rounds=1),
         "guoyu-nanyi3:115-1:g3": prog_guoyu({ONLY_NY3A[0]: st(1, 0), "龘": st(1, 1)}, stars=1, rounds=1)}
    made.append(write("F-06", "unmapped", "對照表沒有的題目 ID（c9-0、m1-99）與不在教材中的字（龘）", k, PROPOSAL(k)))

    k = {"l10-theme": "dark", "l10-voice": "", "l10-rate": "0.8", "l10-stylus": "1",
         "l10v2-best-handwrite": "9/10", "l10v2-best-choose": "7/10", "l10-best-write": "8/10", "l10-best-pick": "10/10"}
    made.append(write("F-07", "lesson10", "第十課試作版的所有 key（含第一版的 l10-best-*）；值的格式依 apps/lesson10 程式", k,
                      source="handmade-from-code-format"))

    k = {"ziran-kh3:114-2:g3": prog_items({"c1-0": st(1, 0)}, stars=1, rounds=1),
         "guoyu-nanyi3:115-1:g2": prog_guoyu({ONLY_NY3A[0]: st(1, 0)}, stars=1, rounds=1),
         "ziran-kh3:foo": "bar",
         "ziran-kh3:115-1:g3": prog_items({"c1-0": st(2, 0)}, stars=2, rounds=1),
         "kla:probe:A": "2026-12-15T09:00:00+08:00",
         "kla:probe:A:visits": '["2026-12-15T09:00:00+08:00"]',
         "spotmap:settings": '{"zoom":12}',
         "random-key": "x"}
    made.append(write("F-13", "other-keys", "未知學期、未知代號、同前綴的未知 key、探針 key、其他 Artifact 的 key", k, PROPOSAL(k)))

    sent = [{"w": "魔法", "c": ONLY_NY3A[0], "t": "我會變魔法。", "peek": False, "d": "2026-12-08"}]
    k = {"guoyu-nanyi3:115-1:g1": prog_guoyu({ONLY_NY3A[0]: st(2, 0), ONLY_NY3A[1]: st(1, 1)}, sentences=sent, stars=3, rounds=2),
         "guoyu-nanyi3:115-1:g3": prog_guoyu({ONLY_NY3A[2]: st(1, 0), ONLY_KX1A[0]: st(1, 0)}, stars=2, rounds=1),
         "ziran-kh3:115-1:g1": prog_items({"c1-0": st(1, 0)}, stars=1, rounds=0)}
    made.append(write("F-14", "suspicious-owner", "觸發提示 S1～S4：g1 只有三上的字且有造句、g3 含一上的字、自然有 g1 紀錄", k, PROPOSAL(k)))
    print("產生：" + "、".join(made))

if __name__ == "__main__":
    main()
