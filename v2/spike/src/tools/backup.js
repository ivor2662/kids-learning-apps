// 驗證 #9：備份匯出／匯入。逐一試四種方式，記錄哪些在這個環境可行。
import { $, ls, esc, now, setAuto, copyText } from "../shared/report.js";

const KEYS = ["p:kid-a:115-1", "p:kid-b:115-1"];

function exportData() {
  const data = {};
  for (const k of KEYS) data["klv2:" + k] = ls(k);
  return { app: "kids-learning-v2", v: 1, spike: true, exportedAt: now(), data };
}

function restore(obj) {
  if (!obj || obj.app !== "kids-learning-v2" || obj.v !== 1 || obj.spike !== true || !obj.data) throw new Error("不是米粒學堂的備份檔");
  for (const k of KEYS) {
    const key = "klv2:" + k;
    const item = obj.data[key];
    if (item === null) continue;
    if (!item || item.v !== 1 || !Number.isSafeInteger(item.count) || item.count < 0 ||
        !Array.isArray(item.writes) || item.writes.length > 10 ||
        !item.writes.every(t => typeof t === "string")) throw new Error("測試紀錄格式錯誤");
  }
  for (const k of KEYS) {
    const v = obj.data["klv2:" + k];
    if (!ls(k, v)) throw new Error("儲存失敗，請檢查兩筆紀錄");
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


    if (act === "dl-a") {
      try {
        const url = URL.createObjectURL(new Blob([json], { type: "application/json" }));
        const a = document.createElement("a");
        a.href = url; a.download = "spike-backup.json";
        document.body.appendChild(a); a.click(); a.remove();
        setTimeout(() => URL.revokeObjectURL(url), 5000);
        mark("dl-a", true, "已觸發；請確認是否真的有下載");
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
