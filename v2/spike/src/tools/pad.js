// 驗證 #6a–6e：最小寫字板（Pointer Events）
// 規格依 V2_ARCHITECTURE.md §4.6：pointerType === "pen" 辨識筆、單一 pointerId、setPointerCapture、
// 依 pressure 調線寬、觸控筆模式忽略 touch、touch-action: none（不加 touchmove 備援）。
import { $, esc, setAuto } from "../shared/report.js";

const S = {
  strokes: [],          // { tool: "pen", w: [], pts: [[x,y,p]...] }
  cur: null,
  activeId: null,
  tool: "pen",
  stylusOnly: true,
  pressureOn: true,
  ghost: false,
  stats: { down: { pen: 0, touch: 0, mouse: 0 }, ignoredTouch: 0, otherPointerIgnored: 0, pMin: null, pMax: null, pZero: 0, pHalf: 0, penMoves: 0, coalesced: null, coalescedPts: 0, scrollMoves: 0, zoomChanges: 0, erased: 0, undo: 0, clear: 0 },
};

let cv, ctx, dpr = 1, size = 0, startScroll = 0, startScale = 1;

// 自訂屬性用 light-dark()，getPropertyValue 拿到的是未解析字串；借一個隱藏元素取得實際顏色
let probe = null;
function css(name) {
  if (!probe) { probe = document.createElement("span"); probe.style.display = "none"; document.body.appendChild(probe); }
  probe.style.color = `var(${name})`;
  return getComputedStyle(probe).color || "#000";
}

function resize() {
  dpr = window.devicePixelRatio || 1;
  size = cv.getBoundingClientRect().width;
  cv.width = Math.round(size * dpr);
  cv.height = Math.round(size * dpr);
  redraw();
}

function grid() {
  ctx.save();
  ctx.strokeStyle = css("--line");
  ctx.lineWidth = 1;
  ctx.setLineDash([6, 6]);
  ctx.beginPath();
  ctx.moveTo(size / 2, 0); ctx.lineTo(size / 2, size);
  ctx.moveTo(0, size / 2); ctx.lineTo(size, size / 2);
  ctx.stroke();
  ctx.restore();
  if (S.ghost) {
    ctx.save();
    ctx.globalAlpha = 0.18;
    ctx.fillStyle = css("--ink");
    ctx.font = `${Math.round(size * 0.78)}px "KaiSub", serif`;
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText("秋", size / 2, size / 2 + size * 0.03);
    ctx.restore();
  }
}

function width(p) {
  const base = size / 38;
  if (!S.pressureOn || !(p > 0) || p === 0.5) return base;
  return base * (0.4 + p);
}

function drawStroke(s) {
  ctx.strokeStyle = css("--ink");
  ctx.lineCap = "round";
  ctx.lineJoin = "round";
  const pts = s.pts;
  if (pts.length === 1) {
    ctx.beginPath();
    ctx.fillStyle = css("--ink");
    ctx.arc(pts[0][0], pts[0][1], width(pts[0][2]) / 2, 0, Math.PI * 2);
    ctx.fill();
    return;
  }
  for (let i = 1; i < pts.length; i++) {
    ctx.beginPath();
    ctx.lineWidth = width(pts[i][2]);
    ctx.moveTo(pts[i - 1][0], pts[i - 1][1]);
    ctx.lineTo(pts[i][0], pts[i][1]);
    ctx.stroke();
  }
}

function redraw() {
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.clearRect(0, 0, size, size);
  grid();
  for (const s of S.strokes) drawStroke(s);
  if (S.cur) drawStroke(S.cur);
}

function pos(e) {
  const r = cv.getBoundingClientRect();
  return [e.clientX - r.left, e.clientY - r.top, e.pressure];
}

function notePressure(e) {
  if (e.pointerType !== "pen") return;
  const p = e.pressure;
  if (p === 0) S.stats.pZero++;
  else if (p === 0.5) S.stats.pHalf++;
  if (p > 0) {
    S.stats.pMin = S.stats.pMin == null ? p : Math.min(S.stats.pMin, p);
    S.stats.pMax = S.stats.pMax == null ? p : Math.max(S.stats.pMax, p);
  }
}

function eraseAt(x, y) {
  const r = size / 22;
  const before = S.strokes.length;
  S.strokes = S.strokes.filter((s) => !s.pts.some(([px, py]) => (px - x) ** 2 + (py - y) ** 2 < r * r));
  if (S.strokes.length !== before) { S.stats.erased += before - S.strokes.length; redraw(); }
}

function accept(e) {
  if (e.pointerType === "pen") return true;
  if (S.stylusOnly) { if (e.pointerType === "touch") S.stats.ignoredTouch++; return false; }
  return true;
}

function onDown(e) {
  S.stats.down[e.pointerType] = (S.stats.down[e.pointerType] || 0) + 1;
  if (S.activeId !== null) { S.stats.otherPointerIgnored++; return; }
  if (!accept(e)) { paintStats(); return; }
  e.preventDefault();
  S.activeId = e.pointerId;
  try { cv.setPointerCapture(e.pointerId); } catch (err) { /* 略過 */ }
  startScroll = window.scrollY;
  startScale = window.visualViewport ? window.visualViewport.scale : 1;
  notePressure(e);
  const p = pos(e);
  if (S.tool === "eraser") { eraseAt(p[0], p[1]); return; }
  S.cur = { pts: [p] };
  redraw();
}

function onMove(e) {
  if (e.pointerId !== S.activeId) return;
  e.preventDefault();
  let evs = [e];
  if (typeof e.getCoalescedEvents === "function") {
    S.stats.coalesced = true;
    const c = e.getCoalescedEvents();
    if (c && c.length) { evs = c; S.stats.coalescedPts += c.length; }
  } else if (S.stats.coalesced === null) S.stats.coalesced = false;
  for (const ev of evs) {
    notePressure(ev);
    if (ev.pointerType === "pen") S.stats.penMoves++;
    const p = pos(ev);
    if (S.tool === "eraser") eraseAt(p[0], p[1]);
    else if (S.cur) S.cur.pts.push(p);
  }
  if (S.cur) redraw();
}

function onUp(e) {
  if (e.pointerId !== S.activeId) return;
  S.activeId = null;
  if (S.cur) { S.strokes.push(S.cur); S.cur = null; }
  if (Math.abs(window.scrollY - startScroll) > 2) S.stats.scrollMoves++;
  const sc = window.visualViewport ? window.visualViewport.scale : 1;
  if (Math.abs(sc - startScale) > 0.01) S.stats.zoomChanges++;
  redraw();
  paintStats();
}

function paintStats() {
  const s = S.stats;
  const spread = s.pMin != null && s.pMax != null ? (s.pMax - s.pMin) : null;
  $("#padStats").innerHTML = `
    <tr><th>6a 筆按下次數（pen）</th><td>${s.down.pen}　<small class="muted">手指 touch ${s.down.touch}、滑鼠 ${s.down.mouse || 0}</small></td></tr>
    <tr><th>6b 筆壓範圍</th><td>${s.pMin == null ? "—" : `${s.pMin.toFixed(3)} ～ ${s.pMax.toFixed(3)}（差 ${spread.toFixed(3)}）`} <span class="${spread == null ? "" : spread >= 0.3 ? "good" : "bad"}">${spread == null ? "" : spread >= 0.3 ? "≥ 0.3" : "< 0.3"}</span><br><small class="muted">壓力為 0 的點 ${s.pZero}、固定 0.5 的點 ${s.pHalf}</small></td></tr>
    <tr><th>6c getCoalescedEvents</th><td>${s.coalesced === null ? "還沒寫" : s.coalesced ? `支援（補點 ${s.coalescedPts}）` : "不支援"}</td></tr>
    <tr><th>6d 被忽略的手指／手掌觸點</th><td>${s.ignoredTouch}　<small class="muted">寫字時頁面捲動 ${s.scrollMoves} 次、縮放 ${s.zoomChanges} 次</small></td></tr>
    <tr><th>6e 橡皮擦擦掉筆畫</th><td>${s.erased}　<small class="muted">擦掉一筆 ${s.undo} 次、全部擦掉 ${s.clear} 次</small></td></tr>`;
  setAuto("6", {
    penDown: s.down.pen, touchDown: s.down.touch, pressureMin: s.pMin, pressureMax: s.pMax, pressureSpread: spread,
    pressureZero: s.pZero, pressureHalf: s.pHalf, coalesced: s.coalesced, ignoredTouch: s.ignoredTouch,
    otherPointerIgnored: s.otherPointerIgnored, scrollMoves: s.scrollMoves, zoomChanges: s.zoomChanges, erased: s.erased,
    pointerEvents: "PointerEvent" in window,
  });
}

function paintTools() {
  for (const b of document.querySelectorAll("#padTools [data-tool]")) b.classList.toggle("on", b.dataset.tool === S.tool);
  $("#padStylus").classList.toggle("on", S.stylusOnly);
  $("#padStylus").textContent = S.stylusOnly ? "✒️ 只用觸控筆：開" : "✒️ 只用觸控筆：關（手指也能寫）";
  $("#padPressure").classList.toggle("on", S.pressureOn);
  $("#padPressure").textContent = S.pressureOn ? "筆壓粗細：開" : "筆壓粗細：關（固定粗細）";
  $("#padGhost").classList.toggle("on", S.ghost);
}

export function initPad() {
  cv = $("#pad");
  ctx = cv.getContext("2d");
  cv.addEventListener("pointerdown", onDown);
  cv.addEventListener("pointermove", onMove);
  cv.addEventListener("pointerup", onUp);
  cv.addEventListener("pointercancel", onUp);
  new ResizeObserver(resize).observe(cv);
  $("#padTools").addEventListener("click", (e) => {
    const b = e.target.closest("button");
    if (!b) return;
    if (b.dataset.tool) S.tool = b.dataset.tool;
    if (b.id === "padUndo") { S.strokes.pop(); S.stats.undo++; }
    if (b.id === "padWipe") { S.strokes = []; S.stats.clear++; }
    if (b.id === "padStylus") S.stylusOnly = !S.stylusOnly;
    if (b.id === "padPressure") S.pressureOn = !S.pressureOn;
    if (b.id === "padGhost") S.ghost = !S.ghost;
    if (b.id === "padTheme") {
      const root = document.documentElement;
      const dark = root.dataset.theme ? root.dataset.theme === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
      root.dataset.theme = dark ? "light" : "dark";
    }
    paintTools();
    redraw();
    paintStats();
  });
  paintTools();
  paintStats();
  $("#padSupport").innerHTML = "PointerEvent" in window
    ? `<b class="good">支援 Pointer Events</b>`
    : `<b class="bad">不支援 Pointer Events</b>`;
}
