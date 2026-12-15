// 驗證 #9：備份匯出／匯入。逐一試六種方式，記錄哪些在這個環境可行。
import { $, ls, esc, now, setAuto, copyText, getDb, withTimeout } from "../shared/report.js";

const KEYS = ["p:kid-a:115-1", "p:kid-b:115-1"];

function exportData() {
  const data = {};
  for (const k of KEYS) data["klv2:" + k] = ls(k);
  return { app: "kids-learning-v2", v: 1, spike: true, exportedAt: now(), data };
}

function restore(obj) {
  if (!obj || obj.app !== "kids-learning-v2" || !obj.data) throw new Error("不是米粒學堂的備份檔");
  for (const k of KEYS) {
    const v = obj.data["klv2:" + k];
    ls(k, v == null ? null : v);
  }
}

const out = {};
function mark(id, ok, msg) {
  out[id] = { ok, msg, at: now() };
  const el = $(`#bk-${id}`);
  if (el) el.innerHTML = `<span class="${ok ? "good" : "bad"}">${ok ? "✓" : "✗"}</span> ${esc(msg)}`;
  setAuto("9", { methods: out });
}

export function initBackup(onRestored) {
  const box = $("#backup");
  box.addEventListener("click", async (e) => {
    const b = e.target.closest("button[data-bk]");
    if (!b) return;
    const act = b.dataset.bk;
    const json = JSON.stringify(exportData(), null, 1);

    if (act === "dl-cap") {
      mark("dl-cap", false, "等待中…");
      try {
        const dl = await withTimeout(window.claude && window.claude.use ? window.claude.use("downloads") : Promise.resolve(null), 15000);
        if (!dl) { mark("dl-cap", false, "這個畫面沒有下載能力（null）"); return; }
        await dl.save({ filename: `米粒學堂備份-測試-${now().slice(0, 10)}.json`, data: new Blob([json], { type: "application/json" }) });
        mark("dl-cap", true, "已送出儲存，請確認檔案有沒有出現在「檔案」App");
      } catch (err) { mark("dl-cap", false, "失敗：" + (err && (err.code || err.message) || err)); }
    }

    if (act === "dl-a") {
      try {
        const url = URL.createObjectURL(new Blob([json], { type: "application/json" }));
        const a = document.createElement("a");
        a.href = url; a.download = "spike-backup.json";
        document.body.appendChild(a); a.click(); a.remove();
        setTimeout(() => URL.revokeObjectURL(url), 5000);
        mark("dl-a", true, "已觸發；請確認是否真的有下載（預期會被擋）");
      } catch (err) { mark("dl-a", false, "失敗：" + err); }
    }

    if (act === "copy") {
      const ok = await copyText(json);
      $("#bkText").value = json;
      mark("copy", ok, ok ? "已複製到剪貼簿；貼到備忘錄確認內容" : "無法自動複製，已放到下面文字框，請手動全選複製");
    }

    if (act === "paste") {
      try {
        restore(JSON.parse($("#bkText").value));
        mark("paste", true, "已從文字還原");
        onRestored && onRestored();
      } catch (err) { mark("paste", false, "還原失敗：" + err.message); }
    }

    if (act === "db") {
      mark("db", false, "等待中…");
      const db = await withTimeout(getDb(), 15000);
      if (!db) { mark("db", false, "沒有雲端資料能力（可能沒連網）"); return; }
      try {
        await db.doc("backup/spike-test").set({ json, savedAt: now() });
        const snap = await db.doc("backup/spike-test").get();
        const back = snap.exists ? JSON.parse(snap.data().json) : null;
        mark("db", !!back, back ? "已寫入雲端並讀回成功（需要網路）" : "寫入後讀不回來");
      } catch (err) { mark("db", false, "失敗：" + (err && err.message || err)); }
    }
  });

  $("#bkFile").addEventListener("change", async (e) => {
    const f = e.target.files && e.target.files[0];
    if (!f) return;
    try {
      restore(JSON.parse(await f.text()));
      mark("file", true, `已從檔案還原（${f.name}）`);
      onRestored && onRestored();
    } catch (err) { mark("file", false, "匯入失敗：" + err.message); }
    e.target.value = "";
  });
}
