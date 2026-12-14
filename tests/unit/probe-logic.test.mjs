// T-ENV-03（彈窗判斷）、T-ENV-04（報告不含任何值）
import { test } from "node:test";
import assert from "node:assert/strict";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const L = require("../../tools/env-probe/probe-logic.js");

const R = (value, threw = false) => ({ value, threw });

test("T-ENV-03 confirm：回傳 true 即判定可用，不需問家長", () => {
  assert.equal(L.classifyDialog("confirm", R(true), undefined, 1).verdict, "available");
});
test("T-ENV-03 confirm：回傳 false 先問家長，不依時間判斷", () => {
  assert.equal(L.classifyDialog("confirm", R(false), undefined, 1).verdict, "ask");
  assert.equal(L.classifyDialog("confirm", R(false), "notSeen", 1).verdict, "blocked");
  assert.equal(L.classifyDialog("confirm", R(false), "seenOther", 1).verdict, "retry");
  assert.equal(L.classifyDialog("confirm", R(false), "seenOther", 2).verdict, "inconclusive");
  assert.equal(L.classifyDialog("confirm", R(false), "unsure", 1).verdict, "inconclusive");
});
test("T-ENV-03 prompt：只有回傳 ok7 才是可用", () => {
  assert.equal(L.classifyDialog("prompt", R("ok7"), undefined, 1).verdict, "available");
  assert.equal(L.classifyDialog("prompt", R(" ok7 "), undefined, 1).verdict, "available");
  assert.equal(L.classifyDialog("prompt", R(null), undefined, 1).verdict, "ask");
  assert.equal(L.classifyDialog("prompt", R(""), "notSeen", 1).verdict, "blocked");
  assert.equal(L.classifyDialog("prompt", R("abc"), "seenOther", 1).verdict, "retry");
  assert.equal(L.classifyDialog("prompt", R("abc"), "seenOther", 2).verdict, "inconclusive");
});
test("T-ENV-03 alert：沒有回傳值，只依家長回答", () => {
  assert.equal(L.classifyDialog("alert", R(undefined), undefined, 1).verdict, "ask");
  assert.equal(L.classifyDialog("alert", R(undefined), "seen", 1).verdict, "available");
  assert.equal(L.classifyDialog("alert", R(undefined), "notSeen", 1).verdict, "blocked");
  assert.equal(L.classifyDialog("alert", R(undefined), "unsure", 1).verdict, "inconclusive");
});
test("T-ENV-03 呼叫丟出例外：判定被封鎖", () => {
  for (const k of ["confirm", "prompt", "alert"]) assert.equal(L.classifyDialog(k, R(undefined, true), undefined, 1).verdict, "blocked");
});
test("T-ENV-03 判斷結果與經過時間無關（函式不接受時間參數）", () => {
  assert.equal(L.classifyDialog.length, 4);
});

test("T-ENV-04 報告只含 key 名稱與數量，不含任何值，也不呼叫 getItem", () => {
  const secrets = ["SECRET-句子-Hannah-去公園", "{\"stars\":999}", "VALUE-xyz-7788"];
  const data = {
    "guoyu-nanyi3:115-1:g1": secrets[0],
    "ziran-kh3:115-1:g3": secrets[1],
    "kz:theme": "dark-SECRET",
    "l10v2-best-choose": secrets[2],
    "kla:probe:B": "2026-12-15",
    "someone-else-artifact": "OTHER-ARTIFACT-SECRET",
  };
  const keys = Object.keys(data);
  let getItemCalls = 0;
  const storage = { get length() { return keys.length; }, key: (i) => keys[i] ?? null, getItem: () => { getItemCalls++; return null; } };
  const r = L.listKeyNames(storage);
  assert.equal(r.ok, true);
  const cats = L.classifyKeys(r.names);
  const text = L.buildReport({ probeId: "A", categories: cats, otherProbeSeen: r.names.includes("kla:probe:B") });
  assert.equal(getItemCalls, 0);
  for (const v of Object.values(data)) assert.ok(!text.includes(v), "報告不得包含值：" + v);
  assert.ok(text.includes("guoyu-nanyi3:115-1:g1"), "應列出 App 的 key 名稱");
  assert.ok(!text.includes("someone-else-artifact"), "其他 key 只計數，不列名稱");
  assert.equal(cats.other.count, 1);
  assert.equal(cats.guoyu.count, 1);
  assert.equal(cats.l10.count, 1);
  assert.equal(cats.probe.count, 1);
});
test("T-ENV-04 localStorage 存取丟出例外時，報告記錄錯誤而不中斷", () => {
  const storage = { get length() { throw Object.assign(new Error("x"), { name: "SecurityError" }); }, key: () => null };
  const r = L.listKeyNames(storage);
  assert.equal(r.ok, false);
  assert.equal(r.error, "SecurityError");
});
