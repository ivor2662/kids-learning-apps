"""Fixture 格式檢查（L1，不需瀏覽器）。"""
import json, pathlib, re, pytest

FX = pathlib.Path(__file__).resolve().parent / "fixtures"
FILES = sorted(FX.glob("F-*.json"))
KID = re.compile(r"^kid_[a-hjkmnp-z2-9]{6}$")

def test_expected_fixtures_present_for_2_0():
    ids = {f.name.split("-")[0] + "-" + f.name.split("-")[1] for f in FILES}
    assert {"F-01", "F-02", "F-03", "F-04", "F-05", "F-06", "F-07", "F-13", "F-14"} <= ids

@pytest.mark.parametrize("path", FILES, ids=[f.stem for f in FILES])
def test_fixture_format(path):
    fx = json.loads(path.read_text(encoding="utf-8"))
    assert set(fx) <= {"_meta", "keys", "decisions"}
    assert fx["_meta"]["id"] == path.name[:4] and fx["_meta"]["source"]
    assert all(isinstance(k, str) and isinstance(v, str) for k, v in fx["keys"].items()), "keys 必須是 key → 原始字串"
    if "decisions" in fx:
        d = fx["decisions"]
        assert set(d) <= {"enrollmentConfirmed", "assign"}
        for src, kid in d.get("assign", {}).items():
            assert src in fx["keys"], f"指定的來源不存在：{src}"
            assert kid == "uncertain" or KID.match(kid), kid
    # 身分欄位不得含孩子的名字（T-PRIV-01 的精神；造句內容不在此限）
    for k in fx["keys"]:
        assert not re.search(r"hannah|kyle", k, re.I)

def test_F02_covers_required_events():
    fx = json.loads((FX / "F-02-typical.json").read_text(encoding="utf-8"))
    k = fx["keys"]
    for need in ("guoyu-nanyi3:115-1:g1", "guoyu-nanyi3:115-1:g3", "ziran-kh3:115-1:g1", "ziran-kh3:115-1:g3", "shehui-kh3:115-1:g3",
                 "kz:theme", "kz:rate", "kz:stylus", "kz:lastKid"):
        assert need in k, need
    g3 = json.loads(k["guoyu-nanyi3:115-1:g3"])
    assert len(g3["sentences"]) == 2 and {s["peek"] for s in g3["sentences"]} == {True, False}
    assert any(v["w"] > 0 for v in g3["chars"].values()) and any(v["peek"] > 0 for v in g3["chars"].values())
    z = json.loads(k["ziran-kh3:115-1:g3"])
    assert any(v["peek"] > 0 for v in z["items"].values()) and any(i.startswith("c") for i in z["items"]) and any(i.startswith("m") for i in z["items"])
    # 劇本中國語三年級的語詞練習只做 4 題就離開：作答數不是 10 的倍數
    assert g3["answered"] % 10 != 0
