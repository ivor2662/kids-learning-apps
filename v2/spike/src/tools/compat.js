// 驗證 #8：esbuild（target es2020）產物相容性。
// 這裡刻意使用正式版會用到的語法與 API；esbuild 會把超過 es2020 的語法（例如 class 欄位）降轉。
import { $, esc, setAuto } from "../shared/report.js";

class Counter {
  count = 0;            // class 欄位（ES2022 語法，由 esbuild 降轉）
  static made = 0;
  constructor(start) { this.count = start ?? 0; Counter.made += 1; }
  add(n = 1) { this.count += n; return this; }
}

const checks = [
  ["可選鏈 ?.", () => ({ a: { b: 1 } })?.a?.b === 1 && ({})?.x?.y === undefined],
  ["空值合併 ??", () => (null ?? 5) === 5 && (0 ?? 5) === 0],
  ["class 欄位與靜態欄位", () => new Counter(2).add().count === 3 && Counter.made >= 1],
  ["解構與展開", () => { const { a, ...rest } = { a: 1, b: 2, c: 3 }; return a === 1 && Object.keys(rest).length === 2 && [...[1, 2], 3].length === 3; }],
  ["async / await", async () => (await Promise.resolve(7)) === 7],
  ["Promise.allSettled", async () => (await Promise.allSettled([Promise.resolve(1), Promise.reject(new Error("x"))])).length === 2],
  ["Object.fromEntries", () => Object.fromEntries([["a", 1]]).a === 1],
  ["Array.prototype.flat / at", () => [[1], [2]].flat().length === 2 && [1, 2, 3].at(-1) === 3],
  ["String.replaceAll", () => "a-b-c".replaceAll("-", "") === "abc"],
  ["structuredClone", () => structuredClone({ a: [1] }).a[0] === 1],
  ["Array.from 中文字", () => Array.from("秋千𠀀").length === 3],
  ["Intl 排序（筆畫）", () => typeof new Intl.Collator("zh-Hant-TW-u-co-stroke").compare("一", "二") === "number"],
  ["ResizeObserver", () => typeof ResizeObserver === "function"],
  ["CSS light-dark()", () => CSS.supports("color", "light-dark(#000, #fff)")],
  ["CSS color-mix()", () => CSS.supports("color", "color-mix(in srgb, red 50%, blue)")],
  ["JSON 內嵌題庫解析", () => JSON.parse(document.getElementById("content").textContent).ok === true],
];

export async function initCompat() {
  const rows = [];
  let fails = 0;
  for (const [name, fn] of checks) {
    let ok = false, err = "";
    try { ok = !!(await fn()); } catch (e) { err = String(e && e.message || e); }
    if (!ok) fails++;
    rows.push(`<tr><th>${esc(name)}</th><td class="${ok ? "good" : "bad"}">${ok ? "✓" : "✗ " + esc(err)}</td></tr>`);
  }
  $("#compatTable").innerHTML = rows.join("");
  const errs = window.__spikeErrors || [];
  $("#compatSum").innerHTML = `${checks.length - fails}／${checks.length} 項通過；頁面錯誤 <b class="${errs.length ? "bad" : "good"}">${errs.length}</b> 個`;
  setAuto("8", { passed: checks.length - fails, total: checks.length, failed: rows.filter((r) => r.includes("✗")).map((r) => r.replace(/<[^>]+>/g, " ").trim()), pageErrors: errs });
}
