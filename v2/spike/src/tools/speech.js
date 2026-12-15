// 驗證 #7：語音可用性（speechSynthesis）
import { $, esc, ls, now, setAuto } from "../shared/report.js";

const SAMPLES = [
  { label: "秋", say: "秋" },
  { label: "的（改唸「我的」）", say: "我的" },
  { label: "句子", say: "我們去盪秋千。" },
];
const ENH = /加強|增強|Enhanced|Premium|enhanced|premium/;

let voices = [];
const events = [];

function zhVoices() { return voices.filter((v) => /^zh/i.test(v.lang)); }

function pickDefault() {
  const saved = ls("voice");
  const tw = voices.filter((v) => /zh[-_]TW/i.test(v.lang));
  return voices.find((v) => v.voiceURI === saved)
    || tw.find((v) => ENH.test(v.name) || ENH.test(v.voiceURI))
    || tw[0] || zhVoices()[0] || null;
}

function log(msg) {
  events.push(`${now().slice(11)}　${msg}`);
  $("#spLog").textContent = events.slice(-12).join("\n");
}

function paint() {
  const zh = zhVoices();
  const tw = voices.filter((v) => /zh[-_]TW/i.test(v.lang));
  const enh = tw.filter((v) => ENH.test(v.name) || ENH.test(v.voiceURI));
  const def = pickDefault();
  $("#spSummary").innerHTML = !("speechSynthesis" in window)
    ? `<b class="bad">這個環境沒有 speechSynthesis</b>`
    : `全部語音 ${voices.length} 個；中文 ${zh.length} 個；台灣中文 <b class="${tw.length ? "good" : "bad"}">${tw.length}</b> 個；看起來是加強版 <b>${enh.length}</b> 個`;
  $("#spSel").innerHTML = zh.map((v) =>
    `<option value="${esc(v.voiceURI)}" ${def && v.voiceURI === def.voiceURI ? "selected" : ""}>${esc(v.name)}（${esc(v.lang)}${v.localService ? "，裝置內建" : "，線上"}）</option>`
  ).join("") || `<option>（沒有中文語音）</option>`;
  setAuto("7", {
    supported: "speechSynthesis" in window,
    total: voices.length, zh: zh.length, zhTW: tw.length, enhanced: enh.length,
    zhList: zh.map((v) => `${v.name}|${v.lang}|${v.localService ? "local" : "remote"}`),
  });
}

function speak(text) {
  if (!("speechSynthesis" in window)) { log("不支援語音"); return; }
  const u = new SpeechSynthesisUtterance(text);
  const v = voices.find((x) => x.voiceURI === $("#spSel").value);
  if (v) { u.voice = v; u.lang = v.lang; } else u.lang = "zh-TW";
  u.rate = parseFloat($("#spRate").value);
  u.onstart = () => { log(`開始：${text}`); setAuto("7", { played: true, lastVoice: v ? v.name : "預設" }); };
  u.onend = () => log(`結束：${text}`);
  u.onerror = (e) => { log(`錯誤：${e.error || "unknown"}`); setAuto("7", { lastError: e.error || "unknown" }); };
  speechSynthesis.cancel();
  speechSynthesis.speak(u);
  log(`送出：${text}（速度 ${u.rate}）`);
}

export function initSpeech() {
  const load = () => { voices = "speechSynthesis" in window ? speechSynthesis.getVoices() : []; paint(); };
  load();
  if ("speechSynthesis" in window) speechSynthesis.addEventListener("voiceschanged", () => { load(); log("語音清單更新"); });
  $("#spBtns").innerHTML = SAMPLES.map((s, i) => `<button type="button" data-say="${i}">🔊 ${esc(s.label)}</button>`).join("");
  $("#spBtns").addEventListener("click", (e) => {
    const b = e.target.closest("[data-say]");
    if (b) speak(SAMPLES[+b.dataset.say].say);
  });
  $("#spSel").addEventListener("change", (e) => ls("voice", e.target.value));
  $("#spRate").addEventListener("input", (e) => { $("#spRateOut").textContent = parseFloat(e.target.value).toFixed(1) + "×"; });
  $("#spReload").addEventListener("click", load);
}
