# 測試策略（Phase 2）

版本：草案 7（最終審查補正）　日期：2026-12-15
依據：commit `9dcf568` 的程式碼、[INDEPENDENT_REVIEW.md](INDEPENDENT_REVIEW.md)、[DATA_MIGRATION_SPEC.md](DATA_MIGRATION_SPEC.md)（草案 7）
狀態：**設計文件，尚未實作。**

## 0. 結論

**怎麼衡量**：測試涵蓋程度用「測試案例清單的通過與失敗」衡量，不用估算的百分比。

**「不同 Origin」的假設**：先用獨立的環境探針頁面實測。探針不修改任何 App。

**彈窗判斷**：改用「回傳值證明＋家長觀察」判斷，時間只當輔助紀錄，不能單靠 50 ms 門檻。

**第 8 天持久化**：資料消失只記為「持久化失敗（原因未判定）」，不直接歸因於 ITP 或任何特定政策。

**Fixture**：
- 優先用 commit `9dcf568` 的程式實際操作產生。
- 再用手工建立的邊界案例補足，包括未知學期、未知代號、可疑歸屬、中斷的日誌、各種備份檔。

**畫面回歸**：不再只靠 0.5% 像素差異，改用四道檢查：
1. DOM 與文字快照完全相同
2. 版面量測
3. 分區像素比對
4. 有差異時人工確認

**自動化分層**：Node 單元測試 → Chromium 整合 → WebKit（GitHub Actions）。三層都不能取代 iPad 實機。

**實機環境**：Claude App 內建瀏覽器（孩子實際使用，必須通過）與 iPad Safari（對照組）都要測。

---

## 1. 設計方案

### 1.1 測試分層

| 層級 | 工具 | 執行環境 | 測什麼 | 什麼時候跑 |
| --- | --- | --- | --- | --- |
| L1 單元 | `node --test` | 本機、CI | 移轉、盤點、日誌回復、ID 對照、不變量、備份編解碼、checksum、registry 合併 | 每次 commit |
| L2 教材與規格檢查 | `scripts/validate_content.py` | 本機、CI | 教材格式、ID 唯一、lock 檔、指紋、來源與版本、缺字（允許清單：emoji 相關範圍與 ✓ ★ 等符號）、規格範例與欄位定義一致 | 每次 build |
| L3 整合 | Playwright（Python）＋ Chromium | 本機、CI | 載入建置後的 HTML，注入 Fixture，操作後檢查 localStorage 與畫面 | 每次 build |
| L3W 整合（WebKit） | Playwright ＋ WebKit | GitHub Actions | 與 L3 相同 | push 時 |
| L4 iframe 模擬 | Playwright ＋ `tests/harness/frame.html` | 本機、CI | 放進有 sandbox 屬性的 iframe，模擬彈窗、下載被封鎖 | 每次 build |
| L5 環境探針 | 探針頁面（§3） | iPad 實機 | origin、分區、持久化、彈窗、下載、語音、Pencil | iPadOS 或 Claude App 大改版後 |
| L6 實機驗收 | 人工，依 §6 | iPad：Claude App ＋ Safari | 交付前的最終確認 | 每次交付 |

**限制**：
- WebKit 不等於 iPad Safari，iPad Safari 也不等於 Claude App。
- 本機不能安裝 WebKit，所以 L3W 只在 GitHub Actions 執行。私人 repo 有免費額度，估計每次約 5 分鐘。

### 1.2 Fixture

存放在 `tests/fixtures/<名稱>.json`，格式統一為「key → 原始字串」：

```json
{ "_meta": { "source": "generated-from-9dcf568", "createdAt": "2026-12-20T19:00:00+08:00", "description": "typical" },
  "keys": { "ziran-kh3:115-1:g3": "{\"stars\":3}", "kz:theme": "dark" },
  "decisions": {
    "enrollmentConfirmed": { "115-1": true },
    "assign": { "ziran-kh3:115-1:g1": "kid_p857a5", "ziran-kh3:115-1:g3": "kid_c9ucty" }
  } }
```

`decisions` 是測試用的「家長操作結果」，由測試替家長操作升級確認畫面：
- `enrollmentConfirmed`：第一步學籍確認的答案。
- `assign`：第二步每一筆來源指定的 kidId，或 `"uncertain"`。沒有列出的來源視為還沒選擇。

Fixture 本身（`keys`）只有舊程式寫出的真實資料，不含任何推定的歸屬。名冊只在程式中，所以 Fixture 和預期結果中都只使用 kidId，不使用孩子的名字。

| 編號 | 名稱 | 產生方式 | 內容 | 驗證重點 |
| --- | --- | --- | --- | --- |
| F-01 | `empty` | 手工 | 沒有任何 key | 不需確認，直接建立空白 V2 |
| F-02 | `typical` | **commit 9dcf568 實際操作** | 兩個按鈕、三個 App 各練數回合。包含每一種計分事件（答錯、看答案後答對或答錯、閃卡兩種自評、寫字看範字前後的自評、造句看與不看範例），以及 `kz:*` | 主要移轉基準 |
| F-03 | `guoyu-g1-mixed` | 產生後手工補 | `guoyu-nanyi3:115-1:g1` 同時有一上、三上的字和「蛙」 | 國語查表規則、提示 S1 |
| F-04 | `legacy-lesson-key` | 手工 | 只有 `guoyu-nanyi3:lesson` | 舊殘留當預設值 |
| F-05 | `corrupt` | 手工 | 一份壞掉的 JSON、一份 `null`、一份缺少 `items` | 不崩潰、orphan 原因 `corrupt`、原字串保留 |
| F-06 | `unmapped` | 手工 | `items` 有 `c9-0`；`chars` 有不在教材的字 | 進入 `unmapped`、數量守恆 |
| F-07 | `lesson10` | 產生 | 所有 `l10-*`、`l10v2-*` | 不移轉、不改動、會備份 |
| F-08 | `stale-v2` | 手工 | 有 v2 rec，但沒有 `mig`，也沒有日誌 | 重新移轉時覆寫成正確結果 |
| F-09 | `migrated` | 由 F-02 移轉產生 | v2 ＋ v1 | 冪等 |
| F-10 | `shared-partition` | 手工 | 三科 key 同時存在；registry 已由其他 App 建立 | 合併、不覆蓋 |
| F-11 | `near-quota` | 手工 | 1,000 筆 log ＋ 大量造句，剩餘空間不足 1 MB | 保留規則、寫入失敗處理 |
| F-12 | `ipad-real`（之後才有） | 2-1 上線後，家長匯出的真實備份 | 真實資料 | 移轉在真實資料上成立。**只存在本機，不 commit** |
| F-13 | `other-keys` | 手工 | `ziran-kh3:114-2:g3`、`guoyu-nanyi3:115-1:g2`、`ziran-kh3:foo`、`kla:probe:A`、其他 App 的 key、陌生 key | 盤點完整；orphan 分類正確；不讀不屬於本 App 的值 |
| F-14 | `suspicious-owner` | 手工 | 國語 `g1` 只有三上的字而且有造句；`g3` 含一上的字；自然有 `g1` 紀錄 | 提示 S1～S4 都出現 |
| F-15 | `backups` | 由 F-02、F-09 匯出後手工變化 | v1 備份、v2 備份、checksum 錯、其他 App、版本較新、含不屬於本 App 的 key、重新排版過的檔案 | DATA_MIGRATION_SPEC §6.3 驗證規則 |
| F-16 | `registry-race` | 腳本 | 兩個頁面交錯寫入的時間表 | DATA_MIGRATION_SPEC §5.3 協定 |
| F-17 | `interrupted` | 腳本產生 | 每一種 `op`（migrate、fullRestore、merge、reset、correct、rollback、cleanupV1）各一組：從某個起始狀態出發，在「第 k 個 entry 套用後」中斷，k 從 0 到全部；外加「全部套用、但 phase 仍是 applying」和「phase 已 committed、日誌尚未刪除」兩種；另有無法解析的日誌，以及 T-JNL-21～27 用的結構或語意不合法日誌。起始狀態至少包含：`kla:v2:backup:A` 不存在／已存在；`kla:v2:mig:A` 不存在（沒有舊來源的新裝置）／已存在（`confirmed` 或 `committed`）；`kla:v2:ui:A` 已存在；`kla:v2:failure:A` 不存在／已有其他紀錄 | 啟動時依 `op`、`phase` 復原（T-JNL） |
| F-18 | `reassigned` | 由 F-02 加上不同的 `decisions` | 同一份 F-02 資料，搭配四組 `decisions`：交換（`g1` → `kid_c9ucty`、`g3` → `kid_p857a5`）、兩筆指定給同一個孩子、學籍不正確、一筆「不確定」 | 重新指定、檢查規則、`onHold` |
| F-19 | `per-app-assignment` | 由 F-02 加上 `decisions` | `kz:lastKid = "g1"`；國語依提案指定，自然把 `g1`、`g3` 交換指定 | 各 App 的 `lastKidId` 各自轉換、互不覆蓋 |

**F-02 的產生方式**：
1. 用 Playwright 開啟 commit `9dcf568` 建置出的 HTML。
2. 照固定劇本操作，並把 `Math.random` 換成固定種子的版本，讓結果可以重現。
3. 結束後匯出所有 key。

劇本存成 `tests/fixtures/scripts/typical.py`。F-02 中的孩子代號仍是 `g1`、`g3`，因為這是舊程式寫出的真實格式。

### 1.3 自動化測試案例

**Migration（T-MIG）**：L1

| 編號 | 案例 | 預期 |
| --- | --- | --- |
| T-MIG-01 | F-02，依 `decisions` 指定（與提案相同）後移轉 | I-1～I-10 全部成立；`g1` 來源進 `kid_p857a5`、`g3` 來源進 `kid_c9ucty`；`assignmentMatchesProposal = true`、`dualWrite = true` |
| T-MIG-02 | F-02 移轉兩次 | 輸出相同（忽略時間欄位）；I-6 |
| T-MIG-03 | F-02 移轉後立刻降級 | 與原本的 v1 相同；I-8 |
| T-MIG-04 | F-03，分別用「與提案相同」和「交換」兩組指定各跑一次 | 兩次的題目 ID 完全相同：`g1` 來源的一上字歸 `kx1a`、三上字歸 `ny3a`、「蛙」歸 `kx1a`；`g3` 來源的「蛙」歸 `ny3a`。查表只依來源代號，不依被指定的孩子 |
| T-MIG-05 | F-04 | 兩個孩子的 scope 都等於舊殘留 key 的值 |
| T-MIG-06 | F-05 | 不丟例外；orphan 原因 `corrupt`；原字串保留；`warnings` 有紀錄 |
| T-MIG-07 | F-06 | `c9-0` 和教材外的字進 `unmapped`；I-3 守恆 |
| T-MIG-08 | F-07 | 所有 `l10*` key 一個位元組都沒變 |
| T-MIG-09 | F-08 | 移轉後的 v2 和 F-02 直接移轉的結果相同 |
| T-MIG-10 | 竄改一題教材後移轉 | `state = "blocked"`；不寫任何 v2；v1 不變 |
| T-MIG-11 | F-10 | registry 合併後保留其他 App 寫的內容；prefs 已存在時不被覆蓋 |
| T-MIG-12 | 第 9 步第 3 個 key 寫入失敗 | 依日誌回復：本次寫入的 rec、ui、**registry、prefs**、mig 全部回到寫入前（逐 key 比對原始字串；`mig` 回到 `confirmed`，沒有 `failed` 狀態）；v1 完整；`kla:v2:failure:A` 有一筆 `cause = "writeFailed"`、`failedKey` 是第 3 個 key |
| T-MIG-13 | F-02 移轉後檢查統計 | 所有 `items[*].counters`、`totals.counters` 都是 0；`totals.rounds = 0`；`legacy` 等於 v1（含 `legacy.stars`）；`totals.stars = 0` |
| T-MIG-14 | F-02，`decisions` 為空（沒有學籍確認、沒有指定） | `state = "pendingConfirm"`；**沒有任何 `kla:v2:rec`、`ui`、`prefs`、`registry` 被寫入**；App 以 v1 運作，練習後 v1 key 正常更新 |
| T-MIG-15 | F-02，一筆選「不確定」 | `state = "onHold"`；不寫任何 V2 資料 |
| T-MIG-16 | F-14 | 盤點結果的 S1、S2、S3、S4 各出現在正確的來源上 |
| T-MIG-17 | F-17 的 `migrate` 組（`phase: "applying"`，各個中斷點） | 啟動時依日誌回復；所有 entries 等於操作前（含 registry、prefs、mig）；`kla:v2:failure:A` 有一筆 `cause = "interrupted"`；v1 完整 |
| T-MIG-18 | 第 9 步寫完 registry 後，模擬另一個 App 再寫入 registry 與 prefs，接著讓本 App 後續步驟失敗 | 依 C1：registry 中本次 nonce 的項目改回或移除，另一個 App 寫的保留；prefs 保留另一個 App 的新值；兩種衝突記在 failure key 的 `conflicts`，不寫入 mig；所有自有 key 等於 `before` |
| T-MIG-19 | 確認後、執行前，v1 來源被練習改變 | 偵測到 SHA-256 不同，重新產生盤點結果並要求再確認；不使用舊的確認 |
| T-MIG-20 | F-13 | `114-2`、`g2`、`foo` 列為 orphan（原因正確）；原 key 不變；I-5 成立 |
| T-MIG-21 | 「回到升級前」之後 | v1 等於快照；本 App 的 v2 rec、ui、mig 被刪除；registry、prefs 依 `mig.sharedWrites` 回復 |
| T-MIG-22 | F-18 交換 | `g1` 來源進 `kid_c9ucty`、`g3` 來源進 `kid_p857a5`；I-1～I-10 成立（I-8 以各自的來源比較）；`assignmentMatchesProposal = false`、`dualWrite = false`；學籍不變（`kid_p857a5` 仍是一年級） |
| T-MIG-23 | F-18 兩筆指定給同一個孩子 | 驗證拒絕；不寫任何 V2 資料；`state` 維持 `pendingConfirm` |
| T-MIG-24 | F-18 學籍不正確 | `state = "onHold"`、`holdReason = "enrollmentMismatch"`；不寫任何 V2 資料 |
| T-MIG-25 | 升級確認畫面（L3） | 每一筆來源預設都沒有選取；畫面上不出現「提案：Hannah」之類的推定文字；全部選擇前「開始升級」不能按 |
| T-MIG-26 | 升級後「更正舊資料歸屬」：交換，再交換回來 | 第一次：兩個孩子的 `legacy`、`unmapped`、舊造句互換，`counters`、`rounds`、log、新造句不動，`legacy.stars` 跟著舊資料一起搬、`totals.stars` 不動，`dualWrite = false`，`corrections` 多一筆。第二次之後，紀錄回到更正前（只有 `corrections` 和時間欄位不同）。中途失敗時依日誌回復 |
| T-MIG-27 | F-19：先移轉國語、再移轉自然（同一個分區，模擬 H2），然後反過來再跑一次 | 國語 `ui.lastKidId = kid_p857a5`、自然 `ui.lastKidId = kid_c9ucty`；兩種順序結果相同；`kla:v2:prefs` 沒有 `lastKidId` 欄位；`kz:lastKid` 原字串不變 |

**Schema 一致性（T-SCHEMA）**：L2

| 編號 | 案例 | 預期 |
| --- | --- | --- |
| T-SCHEMA-01 | 解析 DATA_MIGRATION_SPEC 中的 Record、practiceLog、mig、日誌、備份範例 | 每個 JSON 範例都能解析；Record 範例的欄位集合等於 DATA_MIGRATION_SPEC §2.7 三張欄位表；計數器欄位在 item、totals、log 三處完全相同 |
| T-SCHEMA-02 | 移轉與練習產生的每一份 rec、ui、prefs、mig，操作中的日誌，以及 failure key | 分別通過 JSON Schema 驗證：`docs/schema/journal.v2.schema.json`、`failure.v2.schema.json`、`mig.v2.schema.json`（本次已提供），以及 `record.v2`、`ui.v2`、`prefs.v2`（2-0、2-2 時新增）。不能少欄位，也不能多欄位。`prefs` 不得有 `lastKidId`；`mig` 不得有 `failed` 狀態或 `lastFailure`；日誌 entries 不得包含日誌、failure key、快照 |
| T-SCHEMA-03 | failure 紀錄的欄位組合（DATA_MIGRATION_SPEC §4.7 組合表，以及 DATA_MIGRATION_SPEC §4.5「日誌錯誤的分類」）。**應拒絕**：`registryMerge` 搭配 `transaction`；`fullRestore` 搭配 `sharedWrite`；非 `migrate` 卻填 `confirmedAt`；`journal` 階段的 `appliedCount` 不是 0；`invariantFailed` 搭配非 `migrate`；`unknown` 搭配 `rolledBack`；`transaction` 搭配 `notStarted`；`journalUnreadable` 搭配已知 `op` 或非 `journalParseError` 的 cause；`journalUnreadable` 的計數不是 0；`journalInvalid` 搭配 `interrupted`；`unknown` ＋ `journalInvalid` ＋ `journalSemanticInvalid`；`rolledBack` 搭配 `journalSchemaInvalid`；`appliedCount` 大於 `entryCount`。**應通過**：`migrate` 填 `confirmedAt`；`registryMerge` 搭配 `sharedWrite`；`unknown` ＋ `journalUnreadable` ＋ `journalParseError`；`unknown` ＋ `journalInvalid` ＋ `journalSchemaInvalid`；`fullRestore` ＋ `journalInvalid` ＋ `journalSchemaInvalid`；`migrate` ＋ `journalInvalid` ＋ `journalSemanticInvalid` | 應拒絕的組合全部被 `failure.v2.schema.json` 拒絕，其中 `appliedCount` 由執行時驗證器拒絕；應通過的組合全部通過 |

**Storage Persistence（T-PERS）**：L3

| 編號 | 案例 | 預期 |
| --- | --- | --- |
| T-PERS-01 | 練一回合後重新載入 | 星星、題目紀錄、log 都還在 |
| T-PERS-02 | `setItem` 永遠失敗 | 提示「紀錄沒有存到」；練習可以繼續 |
| T-PERS-03 | 讀回的值和寫入的不同 | 視為寫入失敗 |
| T-PERS-04 | F-11 | 剩餘空間不足 1 MB 時，log 上限降為 500 筆；`totals` 不變 |

**Backup／Restore（T-BAK）**：L1 ＋ L3

| 編號 | 案例 | 預期 |
| --- | --- | --- |
| T-BAK-01 | F-02 匯出 → 清空 → 完整還原 | 所有「含」類別 key 的原始字串與匯出前相同 |
| T-BAK-02 | F-09（v2）同上 | 同上；`mig` 也相同 |
| T-BAK-03 | 格式錯誤的 JSON | 拒絕；資料不變 |
| T-BAK-04 | checksum 不符 | **拒絕**；沒有「仍要繼續」選項；資料不變 |
| T-BAK-05 | 其他 App 的備份 | 拒絕，提示是哪一個 App 的備份 |
| T-BAK-06 | 較新的 `formatVersion` | 拒絕 |
| T-BAK-07 | 還原前快照 | 還原後，`kla:snap` 裡有還原前所有會被寫入或刪除的 key |
| T-BAK-08 | 完整還原的刪除步驟中途失敗 | 依日誌回復：被刪除的 key 寫回、被覆寫的 key 復原 |
| T-BAK-09 | 預覽 | 新增、覆寫、刪除的數量，以及每個孩子「目前 → 還原後」的星星、題數，和實際結果一致 |
| T-BAK-10 | 複製文字 → 貼上還原 | 與檔案還原結果相同 |
| T-BAK-11 | **v1 備份完整還原到已 `committed` 的 v2 App** | 本 App 的 `kla:v2:mig` 和所有 `kla:v2:rec` 被刪除；重新載入後 `state = "pendingConfirm"`；確認後的結果等於直接移轉這份 v1 |
| T-BAK-12 | 目前有 `ziran-kh3:115-1:g1`，備份沒有；完整還原 | 該 key 被刪除；共用、附帶、快照、其他 App 的 key 都不受影響 |
| T-BAK-13 | 合併匯入 | 只新增目前不存在的 key；不覆寫、不刪除；`mig`、`ui`、`prefs` 不變 |
| T-BAK-14 | 合併匯入到已 `committed` 的 v2 App：目前只有 `g3` 來源（已指定給 `kid_c9ucty`），備份另外有 `g1` 來源 | `g3` 已存在、略過；`g1` 新增後進入 `pendingConfirm`，沒有預先選取；不能指定給已有 `totals.legacy` 的 `kid_c9ucty`；確認前 V2 紀錄不變 |
| T-BAK-15 | F-13 ＋ F-07 ＋ F-06 匯出 | 未知學期、未知代號、`foo`、`l10*`（國語）都在備份中；其他 App、`kla:probe`、快照、日誌、failure key 都不在 |
| T-BAK-16 | F-17 的 `fullRestore`、`merge` 組（v1 階段的 App） | 啟動時回復到還原前（v2 階段見 T-JNL-01、02） |
| T-BAK-17 | 備份檔重新排版、key 順序打亂 | 仍然通過 checksum |
| T-BAK-18 | 已有 failure key 時：匯出備份；完整還原（備份中沒有 failure key）；合併匯入 | 備份不含 failure key；完整還原與合併匯入都**不刪除也不修改** failure key；備份中如果被手動加入 failure key，驗證時視為「不屬於本 App 的 key」而拒絕 |

**日誌復原（T-JNL）**：L1 ＋ L3。依 DATA_MIGRATION_SPEC §4.5、§4.7。每一項都在中斷後「重新啟動 App」，再逐 key 比對原始字串。

**共通驗收條件**：凡是預期「回復」的案例（T-JNL-01～06、10～16、19、20），都要同時符合以下各點。T-JNL-07（已提交）不回復；T-JNL-08、21～27（安全模式）另有條件。
- C1：復原結束、日誌刪除之後，日誌中每一個 entry 都符合 DATA_MIGRATION_SPEC §4.5「回復目標」表（與 R1、R2 使用同一張表，不另訂規則）：
  - **自有 key**：一律逐位元組等於 `before`；`before = null` 時 key 不存在。
  - **Registry**：沒有外部修改時，逐位元組等於 `before`。有外部修改時，本次 nonce 在 `registryAdds` 中的每個路徑都已改回 `before` 的子值或已移除，其他路徑都等於「R1 開始時的觀察值」，而且 failure 紀錄的 `conflicts` 含 `registryChangedByOther`。
  - **共用值**（prefs、`kz:*`、`l10*`）：沒有外部修改時，逐位元組等於 `before`。有外部修改時，逐位元組等於「R1 開始時的觀察值」（也就是保留另一個 App 的新值），而且 `conflicts` 含 `prefsChangedByOther`。
  
  測試的做法：
  - 在啟動前先把日誌另存一份，並記錄注入的外部修改。
  - 結束後逐一比對。
  - 沒有注入外部修改的案例，所有 entries 都必須等於 `before`。
- C2：`kla:v2:failure:A` 恰好多出一筆紀錄，`id` 等於日誌的 `nonce`，`result = "rolledBack"`；原有的其他紀錄不變。
- C3：mig、backup、ui 的值都沒有被加入任何失敗資訊（由 C1 保證，另外以 schema 確認沒有 `lastFailure` 等欄位）。
- C4：不在日誌 entries 中的 key（failure key 除外）都沒有被改動。

| 編號 | 案例 | 預期 |
| --- | --- | --- |
| T-JNL-01 | **v2 已 committed**；完整還原只完成部分 key 就中斷（日誌 `op = "fullRestore"`、`phase = "applying"`）；用 F-17 的每一個中斷點各跑一次 | 啟動時**不因 `mig.state = committed` 而刪除日誌**；被覆寫的 rec 改回、被刪除的 key 寫回、`kla:v2:mig:A` 仍是原本的 `committed`、registry 移除本次加入的項目；C1～C4 成立；App 以還原前的 v2 狀態運作 |
| T-JNL-02 | 合併匯入中斷（`op = "merge"`，v1 與 v2 階段各一次） | 新增的 key 全部移除；registry 回到合併前；`mig` 沒有被加入新來源；C1～C4 成立 |
| T-JNL-03 | 重設中斷（`op = "reset"`）：雙寫期內刪除了 v2 rec、還沒刪除 v1 key；以及 v1 階段的重設 | v2 rec 與 v1 key 都回到重設前，不會一份有、一份沒有；C1～C4 成立 |
| T-JNL-04 | 更正舊資料歸屬中斷（`op = "correct"`）：第一份 rec 已改、第二份還沒 | 兩份 rec 與 mig 都回到更正前，不會出現兩個孩子同時擁有同一份舊資料；C1～C4 成立 |
| T-JNL-05 | 回到升級前中斷（`op = "rollback"`）；以及清除舊格式中斷（`op = "cleanupV1"`） | 全部 entries 回到操作前，包括 `mig` 仍是 `committed`、v1 key 沒有被刪；C1～C4 成立 |
| T-JNL-06 | 任一種 `op`：全部 entries 已套用並驗證，但 `phase` 還是 `applying` 時中斷 | 仍視為未提交，**全部回復**（提交點是 phase 改為 committed）；C1～C4 成立 |
| T-JNL-07 | 任一種 `op`：`phase` 已改為 `committed`，但還沒刪除日誌時中斷 | 不回復；只刪除日誌；資料等於操作後；failure key **沒有**新增紀錄 |
| T-JNL-08 | 回復時第 2 個 key 寫入失敗（模擬空間已滿） | 進入安全模式：保留日誌、停止寫入交易資料、家長檢視顯示提示；只允許備份與完整還原；完整還原前先把舊日誌存成快照。failure key 有一筆 `result = "rollbackFailed"`；空間已滿、寫不進 failure key 時，安全模式照樣成立。日誌無法解析或不合法的情況見 T-JNL-21～27 |
| T-JNL-09 | 有日誌存在時嘗試開始另一個操作（例如還原中又按重設） | 拒絕；先完成啟動時的復原 |
| T-JNL-10 | 完整還原中斷，**原本不存在** `kla:v2:backup:A`（從未備份或還原過） | 復原後 `kla:v2:backup:A` **不存在**；失敗資訊只在 failure key；C1～C4 成立 |
| T-JNL-11 | 完整還原中斷，**原本已存在** `kla:v2:backup:A` | 復原後 `kla:v2:backup:A` 與原始字串逐位元組相同（沒有 `lastRestoreFailure` 之類的欄位）；C1～C4 成立 |
| T-JNL-12 | 移轉中斷，**原本不存在** `kla:v2:mig:A`（沒有舊來源的新裝置） | 復原後 `kla:v2:mig:A` **不存在**；下次啟動重新確認學籍；failure key 有一筆 `op = "migrate"`；C1～C4 成立 |
| T-JNL-13 | 移轉中斷，**原本已存在** `kla:v2:mig:A`（`state = "confirmed"`，含家長的指定） | 復原後 mig 與原始字串逐位元組相同（仍是 `confirmed`，沒有 `failed`）；下次啟動依 failure key 計算重試次數並沿用原本的確認；連續失敗 3 次後停止自動重試；C1～C4 成立 |
| T-JNL-14 | 重設中斷；`kla:v2:ui:A` 原本已存在（含 `lastKidId`、`scope`） | `kla:v2:ui:A` 與原始字串**逐位元組相同**：沒有被寫入任何失敗資訊；被重設的 rec 與 v1 key 回到重設前；C1～C4 成立 |
| T-JNL-15 | 七種 `op` × F-17 的全部中斷點（性質測試），每個組合跑兩次：不注入外部修改；以及在中斷後、重新啟動前，注入 registry 與 prefs 的外部修改（模擬 H2 下其他 App 寫入） | 每一個組合都符合 C1～C4：failure key 存在。所有**自有** entries 逐位元組等於 `before`。Registry 與共用值依 C1 的規則判斷：沒有外部修改的那一輪全部等於 `before`；有外部修改的那一輪保留外部新值並記錄衝突。另外檢查：嘗試建立 entries 含日誌、failure key 或快照的日誌時被拒絕 |
| T-JNL-16 | 復原寫完 failure key（R3）、還沒刪除日誌（R4）時再次中斷，重新啟動 | 再跑一次復原；entries 不變；failure key 仍只有一筆該 `id` 的紀錄（去重）；最後日誌被刪除 |
| T-JNL-17 | 復原時 failure key 寫入失敗（模擬空間已滿，但交易 key 已回復） | 交易資料仍完整回復並通過 C1；日誌照常刪除；畫面顯示提示；沒有進入安全模式 |
| T-JNL-18 | failure key 的保存與覆寫 | 超過 180 天的紀錄被刪除；超過 20 筆時先刪最舊的已確認紀錄；按「知道了」只改 `acknowledgedAt`；其他紀錄內容不變；任何時候都通過 `failure.v2.schema.json` |
| T-JNL-19 | 共用值被外部修改：完整還原中斷後、重新啟動前，注入外部修改。分兩組執行：<br>(a) 任一 App：另一個 App 修改了 `kla:v2:prefs`（主題改成深色）與 `kz:theme`。<br>(b) **國語**（附帶 key 只在國語的 entries 中）：第十課試作版修改了 `l10-theme`、`l10v2-best-handwrite`，並**新增**一個原本不存在的 `l10v2-best-choose`；同時另有一個 `l10-voice` 沒有被外部修改 | 被外部修改的共用值，**保留 R1 開始時的新值**，逐位元組比對，沒有被改回 `before`：<br>• (a) 的 prefs、`kz:theme`<br>• (b) 的 `l10-theme`、`l10v2-best-handwrite`、新增的 `l10v2-best-choose`<br>沒有被外部修改的 `l10-voice` 等於 `before`。failure 紀錄的 `conflicts` 含 `prefsChangedByOther`。本 App 所有**自有** entries（rec、mig、ui、backup、`guoyu-nanyi3:*`）逐位元組等於 `before`。C2～C4 成立 |
| T-JNL-20 | 移轉中斷後、重新啟動前，另一個 App 在 registry 合併了新的學籍項目；本次 nonce 曾新增一個項目、也修改了一個原本就存在的項目 | 本次新增的項目被移除；本次修改的項目改回 `before` 中的子值；另一個 App 的項目保留；`conflicts` 含 `registryChangedByOther`；所有自有 entries 等於 `before` |
| T-JNL-21 | 語意不合法的日誌：`order` 少列一個 entries 中的 key | R0 第 ③ 步不通過；**不回復任何 key**（所有 localStorage key 與注入前逐位元組相同，failure key 除外）；failure 紀錄 `result = "journalInvalid"`、`cause = "journalSemanticInvalid"`、`op` 為原值；保留日誌並進入安全模式。建立這種日誌時也會被拒絕 |
| T-JNL-22 | `order` 引用一個 entries 中沒有的 key | 同 T-JNL-21（`cause = "journalSemanticInvalid"`） |
| T-JNL-23 | `order` 與 entries 數量不同（含 `order` 有重複項目） | 同 T-JNL-21。數量不同但沒有重複時，記 `cause = "journalSemanticInvalid"`；有重複項目時，R0 第 ② 步就不通過，記 `cause = "journalSchemaInvalid"`，`op` 照記原值 |
| T-JNL-24 | 最後一個 entry 不符合 op 的規則（例如 `fullRestore` 的最後一個不是 `kla:v2:backup:A`；`migrate` 的最後一個 mig 是刪除；`reset` 含寫入） | 同 T-JNL-21（`cause = "journalSemanticInvalid"`） |
| T-JNL-25 | 其他語意規則：entry 是其他 App 的 key（J-4）；非 registry 的 entry 有 `registryAdds`（J-5）；`cleanupV1` 含新格式 key（J-6）；`applied` 超過 entries 數量（J-7） | 同 T-JNL-21（`cause = "journalSemanticInvalid"`） |
| T-JNL-26 | **可以解析、但 `op` 不合法**的日誌：`op` 為不在清單中的字串（例如 `"upgrade"`）、數字、`null`，以及缺少 `op`；另一組是 `op` 合法、但缺少 `entries` | R0 第 ② 步不通過；**不回復任何 key**（所有 key 與注入前逐位元組相同，failure key 除外）；保留日誌並進入安全模式。failure 紀錄 `result = "journalInvalid"`、`cause = "journalSchemaInvalid"`；`op` 不合法時記 `"unknown"`，`op` 合法時照記原值；這些紀錄都通過 `failure.v2.schema.json` |
| T-JNL-27 | **無法解析**的日誌：不是 JSON 的文字、截斷的 JSON，以及合法 JSON 但不是物件（字串、陣列、`null`） | R0 第 ① 步不通過；**不回復任何 key**；保留日誌並進入安全模式。failure 紀錄 `result = "journalUnreadable"`、`cause = "journalParseError"`、`op = "unknown"`、`entryCount = appliedCount = 0`；通過 `failure.v2.schema.json` |

**Kid Data Isolation（T-ISO）**：L3

| 編號 | 案例 | 預期 |
| --- | --- | --- |
| T-ISO-01 | Hannah 練一回合 | Kyle 的紀錄一個位元組都沒變 |
| T-ISO-02 | 切換孩子 | 星星、錯題、scope 各自獨立 |
| T-ISO-03 | 國語 | Hannah：一上的題目和注音介面；Kyle：三上 |
| T-ISO-04 | 加入 `116-1` 學籍（`kid_p857a5` 改成二年級） | Kid ID 不變；`115-1` 的紀錄原封不動而且讀得到；新學期是新的 rec key |
| T-ISO-05 | 同一個分區（模擬 H2）：在國語選 Kyle，再開自然 | 自然的 `ui.lastKidId` 不受影響；國語只改自己的 `ui.lastKidId` |

**隱私（T-PRIV）**：L1 ＋ L3

| 編號 | 案例 | 預期 |
| --- | --- | --- |
| T-PRIV-01 | F-02 升級、練習、匯出備份後，檢查**身分相關欄位**：所有 localStorage 的 key 名稱；`kla:v2:registry`、`kla:v2:prefs`、`kla:v2:ui:*`、`kla:v2:mig:*`、`kla:v2:failure:*` 的完整內容；每份 rec 的 `kidId`、`appId`、`migration`；備份檔的中繼資料、`summary`、`keys` 的 key 名稱 | 不出現名冊中的任何顯示名稱（不分大小寫）；kidId 都符合 `^kid_[a-hjkmnp-z2-9]{6}$`。**不檢查**孩子輸入的造句全文（rec 的 `sentences[].text`、備份 `keys` 中 v1 進度字串裡的造句） |
| T-PRIV-03 | Fixture 中加入一句孩子寫的「Hannah 和 Kyle 去公園。」，升級、練習、備份、完整還原 | 這句話在 rec、v1 key（雙寫）與備份中**逐位元組保持原樣**，沒有被刪除、遮蔽或改寫；T-PRIV-01 仍然通過 |
| T-PRIV-02 | build 時比對三個 App 的名冊與 `content/kids.lock.json` | 三個 App 的 kidId 完全相同；修改、刪除或重複使用 lock 檔中的 ID 時 build 失敗；新增孩子只能新增 ID |

**Registry（T-RGY）**：L1 ＋ L3

| 編號 | 案例 | 預期 |
| --- | --- | --- |
| T-RGY-01 | 同一個 context 開兩個頁面，各自寫入不同學籍 | 最後兩者都在 registry |
| T-RGY-02 | 在「讀」和「寫」之間插入另一個頁面的寫入（F-16） | 被蓋掉的一方偵測到並重新合併；最後雙方的變更都在 |
| T-RGY-03 | 其他頁面改了 registry | `storage` 事件觸發後，記憶體副本更新 |
| T-RGY-04 | registry 是壞掉的 JSON | 練習正常；以程式常數重建；壞的原字串先存快照 |
| T-RGY-05 | 同一個 App 開兩個分頁 | 第二個分頁提示「另一個視窗正在使用」並停止寫入 |

**Item ID Stability（T-ID）**：L1 ＋ L2

| 編號 | 案例 | 預期 |
| --- | --- | --- |
| T-ID-01 | 所有教材的 ID 唯一 | 通過 |
| T-ID-02 | lock 檔的每一個 ID 都還存在，或標成 retired | 刪除一個 ID 時 build 失敗 |
| T-ID-03 | 在單元中間插入一題 | 既有 ID 不變；新題拿新的流水號 |
| T-ID-04 | 改題目文字但沒在 lock 檔寫原因 | build 失敗 |
| T-ID-05 | 對照表 328 筆的 ID 與指紋 | 以目前教材重新計算全部一致（演算法見 DATA_MIGRATION_SPEC §2.3） |

**計分規則（T-RULE）**：L3。欄位名稱依 DATA_MIGRATION_SPEC §2.4。

| 編號 | 案例 | 預期 |
| --- | --- | --- |
| T-RULE-01 | 自動批改，沒看答案就答對 | `correctCount + 1`、`stars + 1` |
| T-RULE-02 | 自動批改，看答案後答對 | `peekCount + 1`、`peekCorrectCount + 1`；`correctCount` 不變；不給星星 |
| T-RULE-03 | 自動批改，答錯（沒看／看過） | `wrongCount` 或 `peekWrongCount` 加一；`wrongAt` 有值；`fixStreak = 0` |
| T-RULE-04 | 閃卡「記住了」／「還不熟」 | `selfKnownCount` 或 `selfWeakCount` 加一；自動批改欄位不變；「記住了」給星星 |
| T-RULE-05 | 寫字：沒看範字自評；看範字後自評 | 沒看：`selfKnownCount`／`selfWeakCount`，寫對了給星星。看過：`peekCount + 1`，再加 `peekSelfKnownCount`／`peekSelfWeakCount`，不給星星 |
| T-RULE-06 | 造句看範例 | 一句最多加一次 `peekCount`；看過的不給星星 |
| T-RULE-07 | 「只練不熟的」篩選 | 舊口徑檢視算出的 `isWeak` 名單，和用同一份資料在 commit 9dcf568 算出的完全相同 |
| T-RULE-08 | **新舊程式對照重播**：同一串操作（固定種子）分別在 9dcf568 與新版執行 | 新版雙寫出的 v1 key 與舊版的 v1 key 解析後相等（含 `stars`）；家長檢視的舊口徑數字相同；新版孩子畫面的星星等於「舊版星星 − 升級時的 `legacy.stars`」，也就是給星星的規則不變 |
| T-RULE-09 | 一回合結束 | 該筆 log 的 `counts` 等於這回合 items 計數器增量的加總；`starsEarned` 等於星星增量；`roundCounted` 符合 DATA_MIGRATION_SPEC §1.7 的加一時機 |

**Full Round（T-ROUND）**：L3

| 編號 | 案例 | 預期 |
| --- | --- | --- |
| T-ROUND-01 | 每個練習完整做完 | 進結果頁；`rounds` 依現行時機加一；新增一筆 `done: true` 的 log |
| T-ROUND-02 | 做到一半回首頁 | 作答過的題目有紀錄；log 記 `done: false` |
| T-ROUND-03 | 「錯的再練一次」 | 只出現上一回合答錯的題目 |

**Reset Scope（T-RESET）**：L3 ＋ L4

| 編號 | 案例 | 預期 |
| --- | --- | --- |
| T-RESET-01 | 重設 Hannah | 只清除 Hannah 在這個 App、這個學期的紀錄；`legacy` 也一起清除（與現行「全部清除」一致） |
| T-RESET-02 | 重設前快照 | `kla:snap` 有重設前的資料 |
| T-RESET-03 | 在禁止彈窗的 iframe 中重設 | 頁面內確認視窗可以完成；不依賴 `confirm()` |

**Rollback（T-RB）**：L1 ＋ L3

| 編號 | 案例 | 預期 |
| --- | --- | --- |
| T-RB-01 | 雙寫期間（`dualWrite = true`），用 9dcf568 的舊程式開啟 | 舊程式讀到最新的數字（等於舊口徑檢視）。`dualWrite = false` 時，v1 key 停在升級當時的原樣 |
| T-RB-02 | 回到升級前 | 同 T-MIG-21 |
| T-RB-03 | 回到升級前之後再升級 | 結果等同第一次升級（需要再確認一次） |

**回歸（T-REG）**：L3

| 編號 | 案例 | 預期 |
| --- | --- | --- |
| T-REG-01 | 既有的 `smoke_test.py` | 全部通過 |
| T-REG-02 | 分區像素比對（§1.4） | 依 §1.4 的區域規則 |
| T-REG-03 | 各練習的題目、選項、答案 | 與 9dcf568 的 DATA 完全相同 |
| T-REG-04 | DOM 與文字快照 | 每個畫面的可見文字、按鈕清單（文字、`aria-label`、`disabled`）、標題階層，與基準**完全相同**；只允許本次交付清單中列出的新增項目 |
| T-REG-05 | 版面量測 | 寫字格寬高等於 `min(92vw,62vh,520px)`（誤差 ±1 px）；觸控目標不小於基準；字型實際解析到 `KaiSub`；沒有任何元素超出視窗寬度 |

**iframe 模擬與探針（T-ENV）**：L4 ＋ L1

| 編號 | 案例 | 預期 |
| --- | --- | --- |
| T-ENV-01 | `sandbox="allow-scripts allow-same-origin"`（沒有 allow-modals、allow-downloads） | 備份可以用「複製文字」完成；重設與還原的確認都能使用 |
| T-ENV-02 | localStorage 存取丟出例外 | 顯示「這個環境無法保存紀錄」；練習仍可進行 |
| T-ENV-03 | 探針的彈窗判斷邏輯（§3.2） | 各種回傳值與家長回答的組合，都判定為正確的「可用／被封鎖／無法判定」 |
| T-ENV-04 | 探針報告 | 用含有特殊字串的 Fixture 測試，報告中只出現 key 名稱與數量，**不出現任何值** |

### 1.4 畫面回歸的判定方式（取代「像素差異 < 0.5%」）

只用全畫面像素百分比，會漏掉小但重要的變化，例如一個字變了、一個按鈕不見；也會被字型反鋸齒等無害差異誤報。改成四道檢查，**前三道全部自動，任何一道失敗就不能合併**。

| 順序 | 檢查 | 判定方式 |
| --- | --- | --- |
| 1 | DOM 與文字（T-REG-04） | 完全相同；只能有交付清單中列出的新增項目 |
| 2 | 版面量測（T-REG-05） | 數值規則 |
| 3 | 分區像素比對（T-REG-02） | 見下方分區規則 |
| 4 | 人工確認 | 任何一張截圖有非零差異時，產生「基準｜新版｜差異」三聯圖放進報告，由家長或開發者逐張確認後才能合併 |

**分區像素比對的規則**：
- 每個畫面依 DOM 位置切成多個區域：題目區、選項區、寫字格、工具列、家長檢視各區塊。
- 動態內容一律遮罩，包括時間、語音清單、亂數順序。截圖前把 `Math.random` 換成固定種子。
- 本次交付**沒有修改**的區域：像素差異必須為 0。
- **有修改**的區域：不設門檻，直接進第 4 道人工確認。
- Chromium 與 WebKit 各自保存基準，不互相比對。

### 1.5 測試報告

`scripts/run_tests.py` 依序執行 L1 → L2 → L3，輸出 `test-output/report.md`。報告內容：
- 每個案例的結果與時間
- 失敗截圖
- 三聯圖
- 使用的 Fixture、build commit

報告附在 PR 中，以案例通過數為準。

---

## 2. 修改範圍

| 檔案 | 類型 |
| --- | --- |
| `tests/unit/*.test.mjs` | 新增：L1 |
| `tests/fixtures/*.json`、`tests/fixtures/scripts/*.py` | 新增：Fixture 與產生劇本 |
| `docs/schema/journal.v2.schema.json`、`failure.v2.schema.json`、`mig.v2.schema.json` | **已提供**（第四輪修訂）：T-SCHEMA-02 |
| `docs/schema/record.v2.schema.json`、`ui.v2.schema.json`、`prefs.v2.schema.json` | 新增：T-SCHEMA-02（2-0、2-2） |
| `tests/integration/*.py` | 新增：L3、L4 |
| `tests/harness/frame.html` | 新增：iframe 模擬頁 |
| `tests/baseline/<engine>/…` | 新增：DOM 快照、量測值、截圖基準 |
| `scripts/validate_content.py`、`scripts/run_tests.py` | 新增 |
| `.github/workflows/test.yml` | 新增：CI，含 WebKit |
| `tools/env-probe/probe.html` | 新增：環境探針 |
| `docs/TESTING.md` | 改寫：Claude App 與 Safari 兩欄 |
| `scripts/smoke_test.py` | 保留，納入 T-REG-01 |
| `apps/*` | **不修改** |

---

## 3. 環境探針：驗證「不同 Origin」的假設

### 3.1 為什麼要驗證

第一階段文件寫「每個 Claude 頁面是獨立的網域」，但沒有在孩子實際使用的環境驗證過。網址都是 `claude.ai/artifact/...`，不同路徑不代表不同 origin。實際隔離方式取決於：
- 頁面是否放在 iframe 裡
- iframe 的來源
- 瀏覽器的儲存分區規則

這個答案會影響：
- 共用 key 是否真的共用
- 跨科儀表板的做法
- 隱私風險（DATA_MIGRATION_SPEC §2.10）

### 3.2 探針頁面規格

這是一個獨立的新頁面 `tools/env-probe/probe.html`，發布成**兩個** Artifact（探針 A、B）。**不讀取、不顯示、不匯出任何 key 的值**，只統計 key 名稱與數量（T-ENV-04）。

| 檢查項目 | 做法 | 回答的問題 |
| --- | --- | --- |
| Origin | `location.origin`、`window.top === window`、`location.ancestorOrigins`、`document.referrer` 的 origin | 在哪個 origin、是否在 iframe 裡 |
| 看得到 App 的 key 嗎 | 依 DATA_MIGRATION_SPEC §6.1 的前綴統計數量，只列 key 名稱 | 與 App 是否同分區 |
| 其他 key | 只顯示「其他：N 個」 | 是否與其他 Artifact 共用 |
| A、B 互看 | 各寫 `kla:probe:<A或B>`，顯示看到幾個對方的標記 | 不同 Artifact 是否互相可見 |
| 持久化 | 每次開啟在 `kla:probe:<A或B>:visits` 加一筆時間 | 關閉後、隔天、第 8 天是否還在 |
| 配額 | `navigator.storage.estimate()`、`persisted()` | 可用空間 |
| `crypto.subtle` | 檢查是否存在 | 記錄用；備份不依賴它 |
| alert、confirm、prompt | 見下方「彈窗判斷」 | 家長重設能不能用 `confirm()` |
| 下載 | 用 Blob 產生下載連結，請家長回報有沒有出現存檔畫面 | 備份能不能存檔 |
| 分享 | `navigator.canShare({ files })`，按下後呼叫 `share` | 能不能存到「檔案」App |
| 選檔 | `<input type=file>`，顯示檔名與大小 | 還原能不能選檔 |
| 剪貼簿 | `clipboard.writeText`／`readText` | 能不能複製備份文字 |
| 語音 | 列出 `zh-TW` 語音，有試聽按鈕 | 能不能用加強版語音 |
| Pencil | 測試區顯示 `touchType`、`force`、`pointerType`、`pressure` | 觸控筆模式能不能用 |
| 視窗尺寸 | 直向、橫向的 `innerHeight`、`visualViewport.height` | 橫向版面可用的高度 |
| 環境資訊 | 由家長在報告中填寫 Claude App 版本、iPadOS 版本 | 結果可以追溯 |
| 報告 | 「複製報告」按鈕，產生純文字 | |

探針不連任何網路。

**彈窗判斷**（取代「50 ms 內返回就判定被封鎖」）

時間不能作為依據：
- 被封鎖時，不同環境可能延遲返回。
- 家長也可能非常快按下按鈕。

所以改用**只有對話框真的出現才可能得到的回傳值**作為證明，再加上家長的觀察。

| 測試 | 指示 | 判定 |
| --- | --- | --- |
| `confirm` | 畫面先寫「接下來會跳出視窗，請按『確定』」，再呼叫 `confirm("請按確定")` | 回傳 `true` → **可用**（被封鎖時只會回傳 `false`）。回傳 `false` → 問家長「剛才有看到視窗嗎？」：家長答「沒有」→ **被封鎖**；答「有，我按了取消」→ 重測一次；仍不確定 → **無法判定** |
| `prompt` | 「請在視窗中輸入 `ok7`」，呼叫 `prompt("請輸入 ok7")` | 回傳 `"ok7"` → **可用**。回傳 `null` 或空字串 → 同上，問家長 |
| `alert` | 呼叫 `alert("看到這個視窗請按好")`，返回後問家長「有沒有看到視窗？」 | `alert` 沒有回傳值，**只依家長回答**判定 |

報告記錄的內容：回傳值、家長的回答、經過的毫秒數（只作輔助紀錄）、最後的判定。判定為「被封鎖」或「無法判定」時，App 一律使用頁面內的確認視窗。這其實是 2-1 的預設做法，所以結果不影響交付，只是記錄環境差異。T-ENV-03 用單元測試涵蓋所有組合。

### 3.3 執行步驟（家長操作，約 20 分鐘，分三天）

| 天數 | 步驟 |
| --- | --- |
| 第 0 天 | 1. 在 **Claude App** 開探針 A，複製報告。<br>2. 開探針 B，複製報告。<br>3. 在 **iPad Safari** 登入 claude.ai，開探針 A、B，各自複製報告。<br>4. 兩個環境都測一次下載、分享、選檔、語音、Pencil、彈窗。<br>5. 報告中填寫 Claude App 與 iPadOS 版本。 |
| 第 1 天 | 在兩個環境開探針 A，確認第 0 天的造訪紀錄還在。 |
| 第 8 天 | 中間 7 天**不要開探針 A**（其他 App 照常使用）。第 8 天在兩個環境開探針 A；同時記錄這段期間有沒有更新 Claude App、更新 iPadOS、清除網站資料、登出或換帳號。 |

### 3.4 怎麼解讀結果

| 觀察結果 | 結論 | 對設計的影響 |
| --- | --- | --- |
| A、B 的 origin 不同；B 看不到 A 的標記；探針看不到 App 的 key | **H1：每個 Artifact 獨立隔離** | 共用 key 實際上不共用；跨科儀表板只能靠匯入備份 |
| A、B 的 origin 相同；B 看得到 A；探針看得到 App 的 key | **H2：共用一個分區** | Registry 協定（DATA_MIGRATION_SPEC §5.3）實際會用到；確認隱私事項（DATA_MIGRATION_SPEC §2.10、§11 #2、#3） |
| Claude App 和 Safari 結果不同 | **H3：依瀏覽環境分區** | 孩子的資料只在 Claude App；TESTING.md 註明「不要用 Safari 開 App」 |
| 第 8 天造訪紀錄還在 | 這次觀察期間**沒有**發生持久化失敗 | 只代表這一次沒消失，不保證以後不會消失；備份仍是必要功能 |
| 第 8 天造訪紀錄**不見了** | **持久化失敗（原因未判定）** | 不歸因於 ITP 或任何特定政策（見下方說明）。處理：<br>1. 備份提醒從 14 天縮短到 5 天<br>2. 重新跑一次觀察，記錄更多環境資訊<br>3. 在 Safari 和 Claude App 分別比對 |

**為什麼不能直接認定是 ITP**：
- 可能的原因有很多：瀏覽器的網站資料清除機制、系統儲存空間不足、App 更新後換了儲存位置、登出或換帳號、手動清除網站資料，或 Claude App 內建瀏覽器自己的規則。
- 探針只能看到「資料不在了」，看不到原因。
- 而且 H2、H3 的情況下，這 7 天裡孩子照常使用其他 App，算不算同一個網站的「使用」，探針也無法判斷。

不論是哪一種情況，DATA_MIGRATION_SPEC 的移轉與備份方式都適用。

---

## 4. 舊資料相容方式

- 所有測試只從外部注入 Fixture、讀取結果，不修改 App。
- F-02 用舊程式產生，測的是**真正的舊格式**。
- T-REG-03 保證教材題目沒有被修改；T-RULE-07、T-RULE-08 保證答題、星星、篩選規則沒有改變。
- T-RB-01 保證雙寫期內退回舊版程式仍然讀得到最新資料（歸屬與提案相同時）。

## 5. 失敗復原方式

| 情況 | 處理 |
| --- | --- |
| L1～L4 任何一項失敗 | 不發布，PR 不可合併 |
| WebKit 失敗但 Chromium 通過 | 不發布；先用探針確認是不是 WebKit 特有的問題 |
| 畫面回歸第 4 道人工確認沒通過 | 不發布 |
| 發布後實機驗收失敗 | 把 Artifact 退回上一版；資料面依 DATA_MIGRATION_SPEC §5.2 處理 |
| 測試本身有誤 | 修正測試要另外 commit 並說明原因；不得為了讓測試通過而放寬不變量或回歸規則 |

## 6. iPad 實機驗收條件

### 6.1 兩個環境的測試矩陣

**Claude App** 必須全部通過。**Safari** 作為對照，結果不同時要記錄並評估，但下表標為「必過」的項目兩個環境都必須通過。

| 項目 | 怎麼測 | 通過條件 | Claude App | Safari |
| --- | --- | --- | --- | --- |
| localStorage 可用 | 探針 | 可以讀寫 | 必過 | 必過 |
| 資料持久化 | 練一回合 → 完全關閉 → 重開 | 紀錄還在 | 必過 | 必過 |
| 第 8 天持久化 | §3.3 | 依 §3.4 記錄 | 必測 | 必測 |
| 不同 Artifact 可見性 | 探針 A、B | 判定 H1、H2 或 H3 | 必測 | 必測 |
| 檔案下載 | 家長檢視「備份成檔案」 | 出現存檔畫面，或明確提示改用複製 | 必測 | 必測 |
| 檔案匯入 | 「從檔案還原」 | 選得到備份檔 | 必測 | 必測 |
| 複製／貼上備份 | 複製 → 清除 → 貼上完整還原 | 資料一致 | 必過 | 必過 |
| checksum 不符 | 手動改一個字再貼上 | 拒絕還原 | 必過 | 必測 |
| alert、confirm、prompt | §3.2 | 有判定結果；重設不依賴 `confirm()` | 必過 | 必測 |
| 升級確認 | 2-2 | 學籍確認、逐筆指定沒有預先選取、兩筆不能指定給同一個孩子 | 必過 | — |
| 名字不入儲存 | 2-2 後用探針看 key 名稱 | 只有 `kid_` 開頭的 ID | 必過 | 必測 |
| 語音 | 國語「唸這個字」 | 有聲音；記錄是否為加強版 | 必測 | 必測 |
| Apple Pencil | 寫字、觸控筆模式 | 手掌不畫線；筆壓有變化 | 必過 | 必測 |
| 橫向版面 | 橫向進寫字練習 | 不捲動也按得到「看答案」（2-3 之後） | 必測 | 必測 |

### 6.2 每次交付的通用條件

1. 在 Claude App 中先備份（2-1 上線前，改用探針記錄 key 數量）。
2. 安裝新版後，家長檢視的數字與第 1 步的截圖一致。
3. Hannah、Kyle 各練一回合，關閉再開，紀錄都在，而且沒有互相影響。
4. 依交付內容，跑完 §6.1 的相關項目。
5. 結果填進 `docs/TESTING.md` 的紀錄表，附上 Claude App 與 iPadOS 版本。

## 7. 預估工時

| 項目 | 人日 |
| --- | --- |
| 環境探針（含彈窗判斷與報告） | 1.0 |
| Fixture 產生劇本與 F-01～F-19 | 1.75 |
| L1 單元測試框架（移轉案例本身列在 DATA_MIGRATION_SPEC §10） | 0.25 |
| L2 教材與規格檢查（含 T-SCHEMA、缺字允許清單） | 0.75 |
| L3：T-PERS、T-ISO、T-RGY、T-RULE、T-ROUND、T-RESET、T-RB | 1.5 |
| T-BAK（17 項） | 1.0 |
| T-JNL（25 項，含 F-17 中斷點產生器、性質測試、外部修改注入、語意驗證）與 T-SCHEMA-03 | 1.0 |
| L4 iframe 模擬與 T-ENV | 0.5 |
| CI（含 WebKit）與 `run_tests.py` | 0.5 |
| T-REG 基準：DOM 快照、版面量測、分區截圖 | 0.75 |
| 改寫 TESTING.md | 0.25 |
| **合計** | **9.25** |

假設：
- 已乘 1.5 倍風險係數。
- 不含家長實機時間：探針約 20 分鐘，分三天；每次交付約 30–45 分鐘；畫面差異人工確認視差異數量而定。
