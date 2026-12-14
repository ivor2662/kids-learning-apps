/* 環境探針的純邏輯（TEST_STRATEGY §3.2）
 * - 不讀取 localStorage 的值，只處理 key 名稱
 * - 同時可在瀏覽器（window.ProbeLogic）與 Node（module.exports）使用，供 T-ENV-03、T-ENV-04 單元測試
 */
(function (root) {
  "use strict";

  // DATA_MIGRATION_SPEC §6.1 的分類，只看 key 名稱
  var CATEGORIES = [
    { id: "guoyu", label: "國語（guoyu-nanyi3:）", test: function (k) { return k.indexOf("guoyu-nanyi3:") === 0; }, listNames: true },
    { id: "ziran", label: "自然（ziran-kh3:）", test: function (k) { return k.indexOf("ziran-kh3:") === 0; }, listNames: true },
    { id: "shehui", label: "社會（shehui-kh3:）", test: function (k) { return k.indexOf("shehui-kh3:") === 0; }, listNames: true },
    { id: "kz", label: "共用設定（kz:）", test: function (k) { return k.indexOf("kz:") === 0; }, listNames: true },
    { id: "l10", label: "第十課（l10-、l10v2-）", test: function (k) { return /^l10(v2)?-/.test(k); }, listNames: true },
    { id: "probe", label: "探針（kla:probe:）", test: function (k) { return k.indexOf("kla:probe:") === 0; }, listNames: true },
    { id: "kla", label: "新格式（kla:）", test: function (k) { return k.indexOf("kla:") === 0; }, listNames: true },
    { id: "other", label: "其他", test: function () { return true; }, listNames: false }
  ];

  function classifyKeys(keyNames) {
    var out = {};
    CATEGORIES.forEach(function (c) { out[c.id] = { label: c.label, count: 0, names: c.listNames ? [] : null }; });
    (keyNames || []).forEach(function (k) {
      if (typeof k !== "string") return;
      for (var i = 0; i < CATEGORIES.length; i++) {
        var c = CATEGORIES[i];
        if (c.test(k)) {
          out[c.id].count++;
          if (c.listNames) out[c.id].names.push(k);
          break;
        }
      }
    });
    Object.keys(out).forEach(function (id) { if (out[id].names) out[id].names.sort(); });
    return out;
  }

  // 只取 key 名稱。storage 需有 length 與 key(i)；絕不呼叫 getItem
  function listKeyNames(storage) {
    var names = [];
    var n = 0;
    try { n = storage.length; } catch (e) { return { ok: false, error: String(e && e.name || e), names: [] }; }
    for (var i = 0; i < n; i++) {
      try { var k = storage.key(i); if (k !== null) names.push(k); } catch (e) { /* 略過 */ }
    }
    return { ok: true, names: names };
  }

  /* 彈窗判斷（取代 50 ms 門檻）
   * kind: "confirm" | "prompt" | "alert"
   * result: { threw: bool, value: 回傳值 }
   * answer: 家長回答；undefined 表示還沒問
   *   confirm/prompt：「notSeen」沒看到視窗；「seenOther」看到了，但按了取消或輸入不同；「unsure」不確定
   *   alert：「seen」「notSeen」「unsure」
   * attempt: 第幾次測試（從 1 開始）
   * 回傳 { verdict: "available" | "blocked" | "inconclusive" | "ask" | "retry", reason }
   */
  function classifyDialog(kind, result, answer, attempt) {
    attempt = attempt || 1;
    if (result && result.threw) return { verdict: "blocked", reason: "呼叫時丟出例外" };
    var v = result ? result.value : undefined;
    if (kind === "confirm") {
      if (v === true) return { verdict: "available", reason: "回傳 true，只有對話框出現並按確定才可能" };
    } else if (kind === "prompt") {
      if (typeof v === "string" && v.trim() === "ok7") return { verdict: "available", reason: "回傳 ok7，只有對話框出現並輸入才可能" };
    } else if (kind === "alert") {
      if (answer === undefined) return { verdict: "ask", reason: "alert 沒有回傳值，只能問家長" };
      if (answer === "seen") return { verdict: "available", reason: "家長看到視窗" };
      if (answer === "notSeen") return { verdict: "blocked", reason: "家長沒看到視窗" };
      return { verdict: "inconclusive", reason: "家長不確定" };
    } else {
      return { verdict: "inconclusive", reason: "未知的類型" };
    }
    // confirm / prompt 沒有得到證明值
    if (answer === undefined) return { verdict: "ask", reason: "沒有得到證明值，需要問家長" };
    if (answer === "notSeen") return { verdict: "blocked", reason: "沒有證明值，家長也沒看到視窗" };
    if (answer === "seenOther") {
      return attempt < 2
        ? { verdict: "retry", reason: "家長看到視窗但操作不同，重測一次" }
        : { verdict: "inconclusive", reason: "重測後仍沒有得到證明值" };
    }
    return { verdict: "inconclusive", reason: "家長不確定" };
  }

  function originOf(url) {
    try { return new URL(url).origin; } catch (e) { return url ? "(無法解析)" : ""; }
  }

  /* 產生報告純文字。state 只能含 key 名稱、數量與環境資訊；本函式不接受任何 storage 物件 */
  function buildReport(state) {
    var L = [];
    var s = state || {};
    L.push("【環境探針報告】探針 " + (s.probeId || "?") + "　版本 " + (s.probeVersion || "?"));
    L.push("時間：" + (s.now || ""));
    L.push("環境（家長填寫）：Claude App 或 Safari = " + (s.envName || "未填") + "；App 版本 = " + (s.appVersion || "未填") + "；iPadOS = " + (s.osVersion || "未填"));
    L.push("");
    L.push("■ Origin");
    L.push("origin：" + (s.origin || ""));
    L.push("在最上層視窗：" + (s.isTop === undefined ? "?" : (s.isTop ? "是" : "否（在 iframe 中）")));
    L.push("ancestorOrigins：" + ((s.ancestorOrigins && s.ancestorOrigins.length) ? s.ancestorOrigins.join(" > ") : "（無）"));
    L.push("referrer origin：" + (s.referrerOrigin || "（無）"));
    L.push("UA：" + (s.ua || ""));
    L.push("");
    L.push("■ localStorage（只列 key 名稱與數量，不含任何值）");
    if (s.storageError) L.push("無法存取：" + s.storageError);
    var cats = s.categories || {};
    Object.keys(cats).forEach(function (id) {
      var c = cats[id];
      var line = c.label + "：" + c.count;
      if (c.names && c.names.length) line += "　[" + c.names.join("、") + "]";
      L.push(line);
    });
    L.push("看得到另一個探針的標記：" + (s.otherProbeSeen === undefined ? "?" : (s.otherProbeSeen ? "是" : "否")));
    L.push("");
    L.push("■ 持久化（本探針的造訪紀錄）");
    L.push("第一次開啟：" + (s.firstSeen || "?") + "；這是第 " + ((s.visits && s.visits.length) || 0) + " 次");
    (s.visits || []).slice(-10).forEach(function (t) { L.push("  " + t); });
    L.push("");
    L.push("■ 儲存配額");
    L.push("estimate：" + (s.estimate || "?") + "；persisted：" + (s.persisted === undefined ? "?" : s.persisted));
    L.push("crypto.subtle：" + (s.cryptoSubtle ? "有" : "沒有"));
    L.push("");
    L.push("■ 彈窗");
    ["confirm", "prompt", "alert"].forEach(function (k) {
      var d = (s.dialogs || {})[k];
      if (!d) { L.push(k + "：未測"); return; }
      L.push(k + "：" + d.verdict + "（" + d.reason + "；回傳 " + d.valueDesc + "；家長回答 " + (d.answer || "—") + "；經過 " + d.ms + " ms，僅供參考）");
    });
    L.push("");
    L.push("■ 檔案與剪貼簿（家長觀察）");
    var f = s.files || {};
    L.push("一般下載：" + (f.download || "未測"));
    L.push("Claude 存檔能力：" + (f.capDownload || "未測"));
    L.push("分享：canShare(files) = " + (f.canShare === undefined ? "?" : f.canShare) + "；結果 = " + (f.share || "未測"));
    L.push("選檔：" + (f.pick || "未測"));
    L.push("剪貼簿：寫入 = " + (f.clipWrite || "未測") + "；讀回 = " + (f.clipRead || "未測"));
    L.push("");
    L.push("■ 語音（zh-TW）");
    if (!s.voices || !s.voices.length) L.push("（沒有或尚未載入）");
    (s.voices || []).forEach(function (v) { L.push("  " + v); });
    L.push("試聽：" + (s.voiceTest || "未測"));
    L.push("");
    L.push("■ Apple Pencil");
    var p = s.pencil || {};
    L.push("touchType：" + (p.touchTypes && p.touchTypes.length ? p.touchTypes.join("、") : "未偵測") + "；最大 force：" + (p.maxForce || 0));
    L.push("pointerType：" + (p.pointerTypes && p.pointerTypes.length ? p.pointerTypes.join("、") : "未偵測") + "；最大 pressure：" + (p.maxPressure || 0));
    L.push("");
    L.push("■ 視窗尺寸");
    var vp = s.viewport || {};
    ["portrait", "landscape"].forEach(function (o) {
      var x = vp[o];
      L.push((o === "portrait" ? "直向" : "橫向") + "：" + (x ? ("inner " + x.iw + "×" + x.ih + "；visualViewport " + x.vw + "×" + x.vh) : "未量到（請轉動 iPad）"));
    });
    return L.join("\n");
  }

  var api = {
    CATEGORIES: CATEGORIES,
    classifyKeys: classifyKeys,
    listKeyNames: listKeyNames,
    classifyDialog: classifyDialog,
    originOf: originOf,
    buildReport: buildReport
  };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.ProbeLogic = api;
})(typeof window !== "undefined" ? window : this);
