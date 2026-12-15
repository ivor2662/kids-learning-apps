// 驗證 #11（新增）：hash 路由。設計文件原本用 #/kid-a/guoyu/... 這種格式；
// 平台說明指出 artifact 網址與 location.hash 之間只傳遞 #name，這裡確認頁面內的 hash 能不能用、重新整理後還在不在。
import { $, ls, esc, setAuto } from "../shared/report.js";

const FORMS = [
  { id: "path", hash: "#/kid-a/guoyu/l03" },
  { id: "plain", hash: "#kid-a-guoyu-l03" },
];

export function initHash() {
  const pending = ls("hash:pending");
  const seen = location.hash;
  const result = ls("hash:result") || {};
  if (pending) {
    result[pending.id] = { set: pending.hash, afterReload: seen, kept: seen === pending.hash };
    ls("hash:result", result);
    ls("hash:pending", null);
  }
  const paint = () => {
    $("#hashNow").textContent = location.hash || "（空）";
    $("#hashOut").innerHTML = FORMS.map((f) => {
      const r = result[f.id];
      return `<tr><th>${esc(f.hash)}</th><td>${r ? (r.kept ? '<b class="good">重新整理後仍在</b>' : `<b class="bad">重新整理後變成「${esc(r.afterReload || "空")}」</b>`) : "還沒測"}</td></tr>`;
    }).join("");
  };
  window.addEventListener("hashchange", paint);
  paint();
  setAuto("11", { results: result });

  $("#hash").addEventListener("click", (e) => {
    const b = e.target.closest("button[data-hash]");
    if (!b) return;
    const f = FORMS.find((x) => x.id === b.dataset.hash);
    try {
      location.hash = f.hash;
    } catch (err) {
      result[f.id] = { set: f.hash, error: String(err) };
      ls("hash:result", result);
      paint();
      return;
    }
    ls("hash:pending", f);
    setTimeout(() => location.reload(), 300);
  });
  $("#hashClear").addEventListener("click", () => { ls("hash:result", null); history.replaceState(null, "", location.pathname + location.search); location.reload(); });
}
