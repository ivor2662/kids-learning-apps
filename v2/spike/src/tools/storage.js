// 驗證 #2a/2b/2c（localStorage 保存）與 #3（多孩子資料隔離）
import { $, ls, esc, now, BUILD, setAuto } from "../shared/report.js";

const SEM = "115-1";
const KIDS = [{ id: "kid-a", name: "一年級 🐣" }, { id: "kid-b", name: "三年級 🦊" }];
const pk = (kid) => `p:${kid}:${SEM}`;

function read(kid) { return ls(pk(kid)) || { v: 1, count: 0, writes: [] }; }
function write(kid) {
  const d = read(kid);
  d.count += 1;
  d.writes = d.writes.concat([now()]).slice(-10);
  return ls(pk(kid), d);
}

// 每次開啟頁面記錄一筆；並與「上次離開前最後看到的資料」（snap）比對，判斷是否保存下來
export function snapshot() {
  ls("snap", { at: now(), commit: BUILD.commit, a: read("kid-a").count, b: read("kid-b").count });
}
function recordLoad() {
  const loads = ls("loads") || [];
  const prev = ls("snap");
  const cur = { at: now(), commit: BUILD.commit, a: read("kid-a").count, b: read("kid-b").count };
  ls("loads", loads.concat([cur]).slice(-30));
  return { prev, cur, total: loads.length + 1 };
}

let loadInfo = null;

function paint() {
  const rows = KIDS.map((k) => {
    const d = read(k.id);
    return `<tr><th>${esc(k.name)}<br><small class="muted">${k.id}</small></th><td><b>${d.count}</b> 筆<br><small class="muted">最後：${esc(d.writes[d.writes.length - 1] || "—")}</small></td></tr>`;
  }).join("");
  $("#stTable").innerHTML = rows;

  const { prev, cur, total } = loadInfo;
  let cont = "這是第一次開啟。先按下面按鈕寫幾筆資料。";
  if (prev) {
    const kept = prev.a === cur.a && prev.b === cur.b;
    cont = `上次離開前：${esc(prev.at)}（版本 ${esc(prev.commit)}，一年級 ${prev.a} 筆、三年級 ${prev.b} 筆）<br>` +
      `這次開啟：${esc(cur.at)}（版本 ${esc(cur.commit)}，一年級 ${cur.a} 筆、三年級 ${cur.b} 筆）<br>` +
      (kept ? `<b class="good">資料和上次離開時一致</b>` : `<b class="bad">資料和上次離開時不同：資料可能沒有保存下來</b>`) +
      (prev.commit !== cur.commit ? `<br><b>頁面版本已更新</b>：可用來判斷 2c「發布新版本後資料還在嗎」。` : "");
  }
  $("#stLoad").innerHTML = `${cont}<br><small class="muted">累計開啟 ${total} 次</small>`;
}

async function persistInfo() {
  const out = {};
  try {
    if (navigator.storage && navigator.storage.persisted) out.persisted = await navigator.storage.persisted();
    if (navigator.storage && navigator.storage.estimate) {
      const e = await navigator.storage.estimate();
      out.usageKB = Math.round((e.usage || 0) / 1024);
      out.quotaMB = Math.round((e.quota || 0) / 1024 / 1024);
    }
  } catch (e) { out.error = String(e); }
  return out;
}

// 自動隔離測試：用暫存 key 模擬兩個孩子各自寫入、重設，確認互不影響
function isolationSelfTest() {
  const a = "p:iso-a:" + SEM, b = "p:iso-b:" + SEM;
  ls(a, { count: 3 }); ls(b, { count: 2 });
  const step1 = (ls(a) || {}).count === 3 && (ls(b) || {}).count === 2;
  ls(b, null);
  const step2 = (ls(a) || {}).count === 3 && ls(b) === null;
  ls(a, null);
  return step1 && step2;
}

export async function initStorage() {
  let available = true;
  try { localStorage.setItem("klv2spike:probe", "1"); localStorage.removeItem("klv2spike:probe"); } catch (e) { available = false; }
  loadInfo = recordLoad();
  const iso = available && isolationSelfTest();
  const pinfo = await persistInfo();
  $("#stAvail").innerHTML = available
    ? `<b class="good">localStorage 可以使用</b>　自動隔離測試：${iso ? '<b class="good">通過</b>' : '<b class="bad">失敗</b>'}` +
      `<br><small class="muted">持久保存：${pinfo.persisted === undefined ? "不支援查詢" : pinfo.persisted ? "是" : "否"}；已用 ${pinfo.usageKB ?? "—"} KB／配額 ${pinfo.quotaMB ?? "—"} MB</small>`
    : `<b class="bad">localStorage 無法使用（被瀏覽器擋住或丟出錯誤）</b>`;
  paint();
  snapshot();

  const prev = loadInfo.prev;
  setAuto("2", { available, loads: loadInfo.total, prevLoad: prev, thisLoad: loadInfo.cur, storage: pinfo });
  setAuto("3", { autoIsolation: iso, kidA: read("kid-a").count, kidB: read("kid-b").count });

  $("#storage").addEventListener("click", async (e) => {
    const b = e.target.closest("button[data-st]");
    if (!b) return;
    const act = b.dataset.st;
    if (act === "a") write("kid-a");
    if (act === "b") write("kid-b");
    if (act === "resetB") ls(pk("kid-b"), null);
    if (act === "resetAll") { ls(pk("kid-a"), null); ls(pk("kid-b"), null); ls("loads", null); }
    if (act === "reload") { location.reload(); return; }
    snapshot();
    paint();
    setAuto("3", { kidA: read("kid-a").count, kidB: read("kid-b").count, lastAction: act });
  });
  // 申請持久保存（Safari 可能直接回 false）
  $("#btnPersist").addEventListener("click", async () => {
    let r = "不支援";
    try { if (navigator.storage && navigator.storage.persist) r = (await navigator.storage.persist()) ? "已允許" : "被拒絕"; } catch (e) { r = "錯誤：" + e; }
    $("#persistOut").textContent = "申請持久保存：" + r;
    setAuto("2", { persistRequest: r });
  });
}
