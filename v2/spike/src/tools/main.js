// 米粒學堂 V2 技術驗證頁 B：儲存、隔離、離線、寫字板、語音、相容、備份、hash
import { $, BUILD, mountVerdicts, mountEnvPicker, mountExport, repaintVerdicts } from "../shared/report.js";
import { initStorage, snapshot } from "./storage.js";
import { initOffline } from "./offline.js";
import { initPad } from "./pad.js";
import { initSpeech } from "./speech.js";
import { initCompat } from "./compat.js";
import { initBackup } from "./backup.js";
import { initHash } from "./hashtest.js";

function errBanner() {
  const errs = window.__spikeErrors || [];
  const el = $("#errBanner");
  el.hidden = !errs.length;
  el.textContent = errs.length ? `頁面發生 ${errs.length} 個錯誤：${errs.slice(-2).join("；")}` : "";
}

(async () => {
  $("#buildInfo").textContent = `版本 ${BUILD.commit}　建置 ${BUILD.time}`;
  let refresh = null;
  mountEnvPicker(() => { repaintVerdicts(); refresh && refresh(); });
  mountVerdicts(() => refresh && refresh());
  initOffline();
  initPad();
  initSpeech();
  initHash();
  await initStorage();
  initBackup(() => { snapshot(); location.reload(); });
  await initCompat();
  refresh = mountExport("tools");
  errBanner();
  window.addEventListener("error", errBanner);
})();
