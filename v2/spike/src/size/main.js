// 驗證 #1：檔案大小與開啟速度。
// 頁面內嵌與四科規模相當的假資料（約 3,000 字的正楷體子集、1,500 題），量測從載入到可點選孩子的時間。
import { $, ls, esc, now, getEnv, BUILD, setAuto, setVerdict, results, repaintVerdicts, mountVerdicts, mountEnvPicker, mountExport } from "../shared/report.js";

const LIMIT_MS = 3000;
const LIMIT_BYTES = 6 * 1024 * 1024;

const tParse0 = performance.now();
const content = JSON.parse(document.getElementById("content").textContent);
const tParse = performance.now() - tParse0;

function renderKids() {
  $("#kids").innerHTML = content.kids.map((k) =>
    `<button type="button" class="kid" data-kid="${esc(k.id)}"><span class="face">${k.face}</span><b>${esc(k.grade)}</b><small>點我看題目</small></button>`
  ).join("");
}

function median(xs) {
  if (!xs.length) return null;
  const s = [...xs].sort((a, b) => a - b);
  const m = s.length >> 1;
  return s.length % 2 ? s[m] : Math.round((s[m - 1] + s[m]) / 2);
}

async function measure() {
  renderKids();
  let tFonts = null;
  try {
    const f0 = performance.now();
    await document.fonts.load('48px "KaiSub"', "秋");
    await document.fonts.ready;
    tFonts = Math.round(performance.now() - f0);
  } catch (e) { /* 不支援 FontFace API 時略過 */ }
  await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
  const shown = Math.round(performance.now());
  const nav = performance.getEntriesByType("navigation")[0];
  const run = {
    at: now(),
    shown,
    parseJson: Math.round(tParse),
    fonts: tFonts,
    domInteractive: nav ? Math.round(nav.domInteractive) : null,
    responseEnd: nav ? Math.round(nav.responseEnd) : null,
    navType: nav ? nav.type : "",
    commit: BUILD.commit,
  };
  const key = "size:runs:" + (getEnv() || "未選環境");
  const runs = (ls(key) || []).concat([run]).slice(-20);
  ls(key, runs);
  paint(run);
}

function paint(run) {
  const key = "size:runs:" + (getEnv() || "未選環境");
  const runs = (ls(key) || []).filter(r => r.commit === BUILD.commit && Number.isFinite(r.shown));
  const last5 = runs.slice(-5).map((r) => r.shown);
  const med = median(last5);
  const bytes = BUILD.bytes || 0;
  const okSize = bytes > 0 && bytes <= LIMIT_BYTES;
  const okTime = last5.length === 5 ? med <= LIMIT_MS : null;
  const canPass = okSize && okTime === true;
  $('[data-v="pass"]').disabled = !canPass;
  if (!canPass && results()["1"]?.verdict === "pass") setVerdict("1", "");
  repaintVerdicts();
  $("#now").innerHTML = run ? `
    <div class="big ${run.shown <= LIMIT_MS ? "good" : "bad"}">${run.shown.toLocaleString()} ms</div>
    <div class="muted">這次從載入到可點選孩子（${esc(run.navType || "")}）</div>
    <table class="kv">
      <tr><th>HTML 下載完成</th><td>${run.responseEnd ?? "—"} ms</td></tr>
      <tr><th>HTML 解析完成</th><td>${run.domInteractive ?? "—"} ms</td></tr>
      <tr><th>題庫 JSON.parse</th><td>${run.parseJson} ms</td></tr>
      <tr><th>字型就緒</th><td>${run.fonts ?? "—"} ms</td></tr>
    </table>` : "";
  $("#summary").innerHTML = `
    <table class="kv">
      <tr><th>檔案大小</th><td class="${okSize ? "good" : "bad"}">${(bytes / 1024 / 1024).toFixed(2)} MB（上限 6 MB）</td></tr>
      <tr><th>字型子集</th><td>${BUILD.fontChars} 字，woff2 ${(BUILD.fontBytes / 1024 / 1024).toFixed(2)} MB</td></tr>
      <tr><th>題目數</th><td>${content.questions.length.toLocaleString()} 題</td></tr>
      <tr><th>已記錄次數</th><td>${runs.length}（取最近 5 次）</td></tr>
      <tr><th>最近 5 次中位數</th><td class="${okTime ? "good" : last5.length < 5 ? "" : "bad"}">${med == null ? "—" : med.toLocaleString() + " ms"}${last5.length < 5 ? `（待測，還差 ${5 - last5.length} 次）` : ""}</td></tr>
    </table>
    <ol class="runs">${runs.slice(-5).map((r) => `<li>${esc(r.at)}　${r.shown.toLocaleString()} ms</li>`).join("")}</ol>`;
  setAuto("1", { bytes, fontChars: BUILD.fontChars, fontBytes: BUILD.fontBytes, questions: content.questions.length, last5, median: med, passSize: okSize, passTime: okTime, sampleCount: last5.length });
  refresh();
}

function showQuestions(kidId) {
  const kid = content.kids.find((k) => k.id === kidId);
  const qs = content.questions.filter((q) => q.grade === kid.gradeNo);
  const pick = [];
  for (let i = 0; i < 6 && qs.length; i++) pick.push(qs[(Math.random() * qs.length) | 0]);
  $("#sample").innerHTML = `<h3>${esc(kid.grade)}的假題目（隨機 6 題，只用來確認資料與字型）</h3>` +
    pick.map((q) => `<div class="q"><div class="qp">${esc(q.prompt)}</div><div class="qo">${q.options.map((o) => `<span>${esc(o)}</span>`).join("")}</div></div>`).join("");
}

document.addEventListener("click", (e) => {
  const k = e.target.closest("[data-kid]");
  if (k) showQuestions(k.dataset.kid);
  if (e.target.closest("#btnClearRuns")) {
    ls("size:runs:" + (getEnv() || "未選環境"), null);
    setVerdict("1", "");
    paint(null);
  }
});

mountEnvPicker(() => paint(null));
mountVerdicts(() => refresh && refresh());
const refresh = mountExport("size");
$('[data-v="pass"]').disabled = true;
measure();
