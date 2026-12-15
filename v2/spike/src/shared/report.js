// 驗證結果的共用工具：localStorage 包裝、測試項目判定、複製與上傳結果。
// 丟棄式驗證程式，不進正式結構。

export const BUILD = globalThis.__BUILD__ || { commit: "dev", time: "" };
const P = "klv2spike:";

export function ls(key, value) {
  try {
    if (value === undefined) {
      const raw = localStorage.getItem(P + key);
      return raw == null ? null : JSON.parse(raw);
    }
    if (value === null) { localStorage.removeItem(P + key); return true; }
    localStorage.setItem(P + key, JSON.stringify(value));
    return true;
  } catch (e) {
    return value === undefined ? null : false;
  }
}

export const $ = (sel, root = document) => root.querySelector(sel);
export const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];

export function esc(s) {
  return String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

export function now() {
  const d = new Date();
  const p = (n) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())} ${p(d.getHours())}:${p(d.getMinutes())}:${p(d.getSeconds())}`;
}

// ---- 測試環境（Safari / Claude App）----
export function getEnv() { return ls("env") || ""; }
export function setEnv(v) { ls("env", v); }

// ---- 每項結果：{ verdict: "pass"|"fail"|"skip"|"", note, auto } ----
function key() { return "results:" + (getEnv() || "未選環境"); }
export function results() { return ls(key()) || {}; }
function save(r) { ls(key(), r); }

export function setAuto(id, data) {
  const r = results();
  r[id] = r[id] || {};
  r[id].auto = Object.assign({}, r[id].auto, data, { at: now() });
  save(r);
}
export function setVerdict(id, verdict, note) {
  const r = results();
  r[id] = r[id] || {};
  if (verdict !== undefined) r[id].verdict = verdict;
  if (note !== undefined) r[id].note = note;
  r[id].judgedAt = now();
  save(r);
}

// 判定按鈕：在每個測試項目的 .verdict[data-id] 容器裡畫出「通過／不通過／略過」與備註
export function mountVerdicts(onChange) {
  for (const box of $$(".verdict[data-id]")) {
    const id = box.dataset.id;
    box.innerHTML = `
      <div class="vrow">
        <button type="button" data-v="pass">✅ 通過</button>
        <button type="button" data-v="fail">❌ 不通過</button>
        <button type="button" data-v="skip">略過</button>
      </div>
      <textarea rows="2" placeholder="備註（看到什麼、數字、哪裡怪）"></textarea>`;
    const paint = () => {
      const cur = results()[id] || {};
      for (const b of $$("button", box)) b.classList.toggle("on", b.dataset.v === cur.verdict);
      const ta = $("textarea", box);
      if (document.activeElement !== ta) ta.value = cur.note || "";
    };
    box.addEventListener("click", (e) => {
      const b = e.target.closest("button[data-v]");
      if (!b) return;
      if (!getEnv()) { flash("請先在最上面選擇測試環境（Safari 或 Claude App）"); return; }
      setVerdict(id, b.dataset.v);
      paint();
      onChange && onChange();
    });
    $("textarea", box).addEventListener("change", (e) => { setVerdict(id, undefined, e.target.value); onChange && onChange(); });
    box._paint = paint;
    paint();
  }
}
export function repaintVerdicts() { for (const box of $$(".verdict[data-id]")) box._paint && box._paint(); }

// ---- 頁面內提示（sandbox 不允許 alert）----
export function flash(msg) {
  let el = $("#flash");
  if (!el) {
    el = document.createElement("div");
    el.id = "flash";
    document.body.appendChild(el);
  }
  el.textContent = msg;
  el.classList.add("show");
  clearTimeout(el._t);
  el._t = setTimeout(() => el.classList.remove("show"), 3200);
}

// ---- 結果輸出 ----
export function env() {
  return {
    ua: navigator.userAgent,
    dpr: window.devicePixelRatio,
    screen: `${screen.width}×${screen.height}`,
    viewport: `${innerWidth}×${innerHeight}`,
    inFrame: window.self !== window.top,
    online: navigator.onLine,
    maxTouchPoints: navigator.maxTouchPoints,
  };
}

export function buildReport(page) {
  return {
    app: "米粒學堂 V2 技術驗證",
    page,
    build: BUILD,
    testEnv: getEnv(),
    exportedAt: now(),
    device: env(),
    results: results(),
  };
}

export async function copyText(text) {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch (e) {
    return false;
  }
}

// 上傳到 artifact 的 db，讓 Claude 直接讀取結果（需要網路；沒有 db 能力時回傳 null）
let dbPromise = null;
export function getDb() {
  if (!dbPromise) {
    dbPromise = (async () => {
      try {
        if (!window.claude || typeof window.claude.use !== "function") return null;
        return await window.claude.use("db");
      } catch (e) {
        return null;
      }
    })();
  }
  return dbPromise;
}

export async function uploadReport(page) {
  const db = await withTimeout(getDb(), 15000);
  if (!db) return { ok: false, why: "這個畫面沒有雲端資料能力（可能沒連網，或不是在 Claude 裡開啟）" };
  const env = getEnv() || "unknown";
  const id = `results/${page}-${env === "Claude App" ? "claude-app" : env === "Safari" ? "safari" : "unknown"}`;
  try {
    await db.doc(id).set({ json: JSON.stringify(buildReport(page)), savedAt: now() });
    return { ok: true, id };
  } catch (e) {
    return { ok: false, why: String(e && e.message || e) };
  }
}

export function withTimeout(p, ms) {
  return Promise.race([p, new Promise((r) => setTimeout(() => r(null), ms))]);
}

// 結果區：複製與上傳
export function mountExport(page) {
  const box = $("#export");
  if (!box) return;
  box.innerHTML = `
    <div class="vrow">
      <button type="button" id="btnCopy">📋 複製測試結果</button>
      <button type="button" id="btnUpload">☁️ 上傳結果給 Claude</button>
    </div>
    <p class="muted" id="exportMsg">兩個環境（Safari、Claude App）各測完後都要上傳一次。上傳需要網路。</p>
    <details><summary>看結果內容</summary><pre id="exportPre"></pre></details>`;
  const pre = $("#exportPre");
  const refresh = () => { pre.textContent = JSON.stringify(buildReport(page), null, 2); };
  refresh();
  box.addEventListener("toggle", refresh, true);
  $("#btnCopy").addEventListener("click", async () => {
    refresh();
    const ok = await copyText(pre.textContent);
    $("#exportMsg").textContent = ok ? "已複製，可以貼到 Claude 對話裡。" : "無法自動複製：請展開「看結果內容」手動選取複製。";
  });
  $("#btnUpload").addEventListener("click", async () => {
    if (!getEnv()) { flash("請先在最上面選擇測試環境"); return; }
    $("#exportMsg").textContent = "上傳中…";
    const r = await uploadReport(page);
    $("#exportMsg").textContent = r.ok ? `已上傳（${r.id}），${now()}` : "上傳失敗：" + r.why + "。請改用「複製測試結果」。";
  });
  return refresh;
}

// 測試環境選擇
export function mountEnvPicker(onChange) {
  const box = $("#envPicker");
  if (!box) return;
  const opts = ["Safari", "Claude App"];
  const paint = () => {
    const cur = getEnv();
    box.innerHTML = `<span>現在用哪裡開啟？</span>` +
      opts.map((o) => `<button type="button" data-env="${o}" class="${o === cur ? "on" : ""}">${o}</button>`).join("");
  };
  box.addEventListener("click", (e) => {
    const b = e.target.closest("button[data-env]");
    if (!b) return;
    setEnv(b.dataset.env);
    paint();
    onChange && onChange();
  });
  paint();
}
