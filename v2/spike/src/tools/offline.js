// 驗證 #4（載入後離線使用）與 #5（離線重新啟動）
import { $, ls, esc, now, setAuto } from "../shared/report.js";

const external = [];

function paintNet() {
  const on = navigator.onLine;
  $("#netState").innerHTML = on ? `<b class="good">● 有網路</b>` : `<b class="bad">● 沒有網路（離線）</b>`;
  $("#extReq").innerHTML = external.length
    ? `<b class="bad">頁面發出 ${external.length} 個外部請求：</b><br>${external.slice(0, 8).map(esc).join("<br>")}`
    : `<b class="good">頁面本身沒有發出任何外部請求</b>`;
}

function logNet(type) {
  const log = (ls("netlog") || []).concat([`${now()}　${type}`]).slice(-20);
  ls("netlog", log);
  $("#netLog").textContent = log.join("\n");
}

export function initOffline() {
  // 記錄頁面本身載入的資源（data: 與 blob: 不算外部）
  const take = (entries) => {
    for (const e of entries) if (/^https?:/.test(e.name) && new URL(e.name).origin !== location.origin) external.push(e.name);
    paintNet();
  };
  try {
    take(performance.getEntriesByType("resource"));
    new PerformanceObserver((l) => take(l.getEntries())).observe({ type: "resource", buffered: false });
  } catch (e) { /* 舊瀏覽器 */ }

  // 這次開啟時是否離線：用來判斷 #5
  const openedOffline = !navigator.onLine;
  logNet(openedOffline ? "開啟頁面（離線狀態）" : "開啟頁面（有網路）");
  window.addEventListener("online", () => { paintNet(); logNet("恢復網路"); });
  window.addEventListener("offline", () => { paintNet(); logNet("網路中斷"); });
  paintNet();
  $("#openedOffline").innerHTML = openedOffline
    ? `<b class="good">這次是在離線狀態下打開的</b>：如果你看到這行字，代表「離線重新啟動」成功。`
    : `這次開啟時有網路。`;
  setAuto("4", { externalRequests: external.length, onlineNow: navigator.onLine });
  if (openedOffline) setAuto("5", { openedOffline: true, at: now() });
}
