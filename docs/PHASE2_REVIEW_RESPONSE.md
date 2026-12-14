# Phase 2 第二輪審查回覆

日期：2026-12-14（第一～五節）；2026-12-15 補充修正（第六節）、第三輪審查修正（第七節）、第四輪審查修正（第八節）、第五輪審查修正（第九節）、最終審查補正（第十節）

對應的分支與文件版本：`docs/phase2-plan` 上的以下文件。

| 文件 | 版本 |
| --- | --- |
| PHASE2_PLAN | 草案 7 |
| DATA_MIGRATION_SPEC | 草案 7 |
| TEST_STRATEGY | 草案 7 |
| docs/schema/*.v2.schema.json | failure 第 3 版；journal 第 2 版；mig 第 1 版 |
| item-id-map-115-1.json | mapVersion 3 |

第一～五節是第二輪審查的回覆（草案 2）。其中與孩子身分、歸屬確認、待確認事項有關的內容，已被**第六節**的補充修正取代；第一節中受影響的列有標示。

範圍：本次只修訂文件。**沒有修改 App 原始碼，沒有執行移轉，沒有發布新版 HTML。**

縮寫：
- DMS = DATA_MIGRATION_SPEC.md
- TS = TEST_STRATEGY.md
- PLAN = PHASE2_PLAN.md
- MAP = migration/item-id-map-115-1.json

---

## 一、孩子身分設計

| # | 要求 | 修正方式 | 文件章節 | 驗收測試 |
| --- | --- | --- | --- | --- |
| 1.1 | 使用 `hannah`、`kyle` 作為永久 Kid ID | 草案 2：全面取代 `kid-01`、`kid-02`。**已由 6.1 取代**：改用不透明 ID `kid_p857a5`、`kid_c9ucty`，Hannah、Kyle 只當顯示名稱 | DMS §2.1；MAP `kids` | T-MIG-01、T-PRIV-01、T-PRIV-02 |
| 1.2 | Kid ID 與年級完全分離 | Kid ID 不含年級；年級只存在學籍中；MAP 移除了 `curricula.*.legacyKidCode`，教材和孩子不再直接綁定 | DMS §2.1、§2.2 | T-ISO-03 |
| 1.3 | 年級由 Enrollment 依學期管理 | `enrollments.json` 以「學期 → kidId → grade、curricula」管理；程式中的 `kid === "g1"` 判斷改成看學籍 | DMS §2.2；MAP `enrollments` | T-ISO-03、T-ISO-04 |
| 1.4 | 所有科目使用相同的 Kid ID | 三個 App 共用 `KID_DIRECTORY` 常數；V2 key 都用 `kidId` | DMS §2.1、§2.5 | T-ISO-01、T-ISO-02 |
| 1.5 | 畫面名稱與內部 ID 分離 | `displayName` 只存在程式常數，只用於畫面；key、紀錄、備份都只用 `kidId`；registry 不存 `displayName` | DMS §2.1、§2.6 | T-SCHEMA-01、T-REG-04 |
| 1.6 | 保留舊 `g1`、`g3` key，並建立明確 Mapping | 舊 key 至少保留 60 天，移轉時一個位元組都不改（I-5）；每筆來源的歸屬、決定、SHA-256 記錄在 `mig.sources`。**已由 6.2 修訂**：常數改名為 `PROPOSED_LEGACY_KID_MAP`，只是提案 | DMS §3.1、§4.4、§4.6；MAP `kids.proposedLegacyKidMap` | T-MIG-01、T-MIG-20 |
| 1.7 | 不得假設舊資料都正確屬於對應孩子；保留盤點與家長確認 | 新增「盤點 → 家長逐筆確認」步驟，提示 S1～S4。確認前 App 維持 v1、不寫任何 V2 資料；任何一筆「不確定」→ `onHold`。確認後來源若被改動，要求重新確認。**已由 6.2 修訂**：加入學籍確認、預設不選取、可以指定給另一個孩子 | DMS §4.2、§4.3 | T-MIG-14、T-MIG-15、T-MIG-16、T-MIG-19 |
| 1.8 | 更新所有 Fixture、Mapping 與測試案例 | Fixture 新增 F-13～F-17，並為家長確認新增 `decisions` 欄位；所有測試改用新的 Kid ID（6.1 後為不透明 ID）；MAP 更新為 mapVersion 3；新增 F-18 | TS §1.2、§1.3；MAP | 全部 T-* |
| 1.9 | 升年級不必改 Kid ID 或搬移歷史紀錄 | 新學期只新增學籍；紀錄 key 依學期分開，舊學期不動 | DMS §2.2 | T-ISO-04 |

## 二、第二輪審查必須修正的問題

| # | 問題 | 修正方式 | 文件章節 | 驗收測試 |
| --- | --- | --- | --- | --- |
| 2.1 | 舊 `r/w/peek` 不得寫入 V2 自動批改統計 | 舊的 `r`、`w`、`peek`、`answered`、`correct`、`rounds` 只放在 `legacy`；V2 計數器與 `totals.rounds` 從 0 開始。畫面上的舊數字由「舊口徑檢視」即時計算，不寫回 V2 統計欄位。**星星餘額**另行處理（見本文件「仍待確認」#1） | DMS §0、§2.7、§3.2；I-1、I-9、I-10 | T-MIG-13、T-RULE-07、T-RULE-08 |
| 2.2 | 補齊 `peekCorrectCount` 等欄位，範例與定義一致 | 定義共用計數器 9 個欄位（含 `peekCorrectCount`、`peekWrongCount`、`peekSelfKnownCount`、`peekSelfWeakCount`），item、totals、log 三處完全同名；Record 範例改為與三張欄位表逐欄一致；另以 JSON Schema 驗證實際產生的紀錄 | DMS §2.4、§2.7 | T-SCHEMA-01、T-SCHEMA-02、T-RULE-01～05 |
| 2.3 | Backup Key Inventory 必須保留該 App 所有舊 key | 從「固定清單」改為「依 App 前綴分類」：舊 App ID 開頭的**所有** key 都屬於該 App，包括未知學期、未知代號、`:lesson` 殘留、未知 key。另外列出共用、附帶（第十課）、復原用、不屬於本 App 五類。只讀取需要備份的類別的值 | DMS §1.5、§6.1 | T-BAK-15、T-MIG-20 |
| 2.4 | 明確定義完整還原與合併匯入 | 完整還原：覆寫，並**刪除**本 App「擁有」類別中、目前有而備份沒有的 key（含 `mig`、所有 `rec`）；共用、附帶 key 不刪。合併匯入：只新增不存在的 key，不覆寫、不刪除。兩者都有預覽、快照、日誌 | DMS §6.4 | T-BAK-12、T-BAK-13、T-BAK-14 |
| 2.5 | V1 備份還原到 V2 App，舊 Migration Marker 不得讓移轉被跳過 | `kla:v2:mig:<app>` 屬於「擁有」類別，完整還原時會依備份內容寫入或**刪除**；v1 備份沒有這個 key，所以會被刪除，`rec` 也一併刪除。重新載入後重新盤點並請家長確認。合併匯入不動 `mig`，加入的舊來源另外進入確認流程 | DMS §6.4 | T-BAK-11、T-BAK-14 |
| 2.6 | Migration 失敗時，所有本次寫入的 V2 key（含 Registry、Prefs）都要能回復 | 寫入前先寫日誌，記錄每個 key 的 `before` 與 `after`；失敗或中斷（啟動時檢查日誌）時逐一回復。共用 key 被其他 App 改過時，registry 只移除本次 nonce 加入的項目，prefs 保留並記錄。完成後把共用 key 的寫入紀錄存在 `mig.sharedWrites`，供「回到升級前」使用 | DMS §4.3、§4.4、§4.5、§5.2 | T-MIG-12、T-MIG-17、T-MIG-18、T-MIG-21 |
| 2.7 | H2 下多個 App 同時更新 Registry 的競爭條件 | 可交換、可重複的合併規則；寫入後讀回並確認自己的變更都在；被覆蓋時重新合併，最多重試 5 次並隨機等待；監聽 `storage` 事件。Registry 只是常數的共享副本，衝突不影響練習與紀錄歸屬。同一個 App 開兩個分頁時，第二個分頁停止寫入 | DMS §2.6、§5.3 | T-RGY-01～05 |
| 2.8 | Practice Log 不得使用語意不明的 `right`、`self` | 改用 `counts` 物件，欄位與共用計數器完全同名，明確區分自動批改、自我評量、看答案後答對或答錯；另外加上 `starsEarned`、`roundCounted` | DMS §2.8 | T-RULE-09、T-SCHEMA-01 |
| 2.9 | Checksum 不符時預設拒絕 | 改為拒絕，一般還原**不提供**「仍要繼續」；checksum 以正規化序列化計算，重新排版不影響；明確說明它只檢查完整性，不是安全機制 | DMS §6.2、§6.3、§2.10 | T-BAK-04、T-BAK-17 |
| 2.10 | 探針不得只依 50 ms 判斷 `confirm`、`prompt` | 改用只有對話框真的出現才會得到的回傳值作為證明（`confirm` 要求按確定得到 `true`；`prompt` 要求輸入 `ok7`）；否則詢問家長有沒有看到視窗；`alert` 只依家長回答。時間只作輔助紀錄 | TS §3.2 | T-ENV-03 |
| 2.11 | 第 8 天資料消失只能記為持久化失敗 | 解讀表改為「持久化失敗（原因未判定）」，列出其他可能原因，並要求記錄 App 與系統更新、清除資料、帳號變動；「沒消失」也只代表這次觀察沒發生。第一階段 A-3 的敘述一併更正 | TS §3.3、§3.4；PLAN §1 | L5 實機（TS §6.1） |
| 2.12 | H2 下造句的個人資訊風險 | 新增隱私風險表：造句是自由輸入，可能有姓名、學校、地址；H2 時其他頁面讀得到。處理：輸入提示、家長逐句刪除、備份檔提示；是否不保存全文列為待確認。名冊不存 localStorage；探針報告不含值 | DMS §2.10、§2.1；TS §3.2 | T-ENV-04；DMS §9 驗收 |
| 2.13 | 截圖回歸不得只用 0.5% 像素差異 | 改為四道檢查：DOM 與文字快照完全相同、版面量測（寫字格尺寸、觸控目標、字型）、分區像素比對（未修改區域差異必須為 0，動態內容遮罩、固定亂數種子、依引擎各自保存基準）、有差異時人工確認三聯圖 | TS §1.4 | T-REG-02、T-REG-04、T-REG-05 |

## 三、架構限制

| 限制 | 對應 | 驗收 |
| --- | --- | --- |
| 單檔 HTML | 模組建置時內嵌；SHA-256 內嵌，不依賴 `crypto.subtle` | build 輸出檢查 |
| 完全離線 | 不連任何網路 | — |
| 不新增付費後端 | 無後端；CI 使用免費額度 | — |
| 不強制 React／Vue | IIFE 模組 | — |
| 不可遺失舊學習紀錄 | 舊 key 保留、快照、日誌、雙寫、orphan 保留並備份 | I-1～I-10；T-MIG-*；T-BAK-* |
| 不修改既有教材內容 | DATA 只新增 `id`、`curriculumId` | T-REG-03 |
| 題目 ID 永久固定 | 對照表凍結；lock 檔 | T-ID-01～05 |
| 不改變答題與星星規則 | 計分事件逐一對照現行程式；舊口徑檢視；新舊程式對照重播 | T-RULE-01～09 |

PLAN §2 有逐條對照。

## 四、資料結構的實際檢查（不只修改文字）

| 檢查 | 方法 | 結果 |
| --- | --- | --- |
| 對照表的 ID 與指紋是否正確 | 從 commit `9dcf568` 的三個 App 樣板取出 DATA，以文件記載的演算法重新計算全部題目 | **328 筆全部一致**：國語 112（南一三上 74、康軒一上 38）、自然 122、社會 94；ID 沒有重複；沒有多出或缺少的項目 |
| 指紋演算法是否和文件一致 | 由實際資料反推並寫入 MAP 與 DMS §2.3 | 國語 `字|注音`、閃卡 `題目|答案`、配對 `圖片代碼|題目|答案` |
| 計分事件分類是否符合現行程式 | 逐一對照 `record()`、`recordPeek()` 的所有呼叫點，以及 `rounds++`、`stars++` 的位置 | 寫入 DMS §1.7、§2.4。重要發現：閃卡沒有看答案；國語「認識生字」不記每一題；造句不呼叫 `record` |
| 文件中的 JSON 範例 | 抽出所有 json 區塊解析 | 全部可以解析 |
| Record 範例與欄位表一致 | 比對範例的欄位集合與 §2.7 三張表；比對 item、totals、log 的計數器名稱 | 一致 |
| 跨文件一致性 | 檢查 `kid-0`、`right`、`self:` 等舊名稱是否殘留；TS 中引用的測試編號都有定義；PLAN、DMS 引用的測試編號都存在於 TS；三份文件的工時加總一致 | 一致。工時（草案 3）：DMS §10 8.75–10.25 ＋ TS §7 8.25 ＋ 2-1 開發 3.25 ＋ 2-3 0.75 ＝ PLAN 21.0–22.5 |

檢查腳本放在工作環境中，沒有提交到 repo，因為本次只提交文件。到 2-0 時會正式化為 `scripts/validate_content.py` 的 T-SCHEMA-01 與 T-ID-05。

## 五、仍待確認

**已由 6.3 取代。** 原本的 6 項已和 PHASE2_PLAN 的 8 項合併重整，結果是 14 項，分成三類：A 家長確認、R 架構審查者確認、E 執行規則。統一的表格放在 DMS §11 與 PLAN §10，兩處內容相同。

---

## 六、補充修正（2026-12-15）

### 6.1 Kid ID 隱私設計（P0）

| 項目 | 修改前（草案 2） | 修改後（草案 3） | 文件章節 | 驗收測試 |
| --- | --- | --- | --- | --- |
| 內部 Kid ID | `hannah`、`kyle`（孩子名字） | `kid_p857a5`、`kid_c9ucty`：一次性隨機產生，不由姓名、年級推導，也不依姓名順序排列 | DMS §2.1；MAP `kids` | T-PRIV-01 |
| 顯示名稱 | 名冊常數，`displayName` = Hannah、Kyle | 不變：名冊常數只用於畫面；**不寫入 localStorage、registry、prefs、紀錄、備份檔** | DMS §2.1、§6.2 | T-PRIV-01、T-REG-04 |
| 永久固定 | 文件中說明 | 新增 `content/kids.lock.json`；build 檢查三個 App 的 ID 相同，而且不得修改、刪除或重複使用；須經架構審查確認（R-1） | DMS §2.1、§7 | T-PRIV-02 |
| localStorage key 與值 | `kla:v2:rec:…:hannah`、`scope.hannah`、`lastKidId: "kyle"`、registry `kids.hannah` | 全部改為不透明 ID | DMS §2.5～§2.7、§3.1、§4.4、§4.5 | T-PRIV-01 |
| 備份檔 | `summary.records[].kid: "kyle"` | 改為 `assignedKidId`；v1 階段一律是 `null`，不顯示推定的孩子 | DMS §6.2 | T-PRIV-01、T-BAK-09 |
| 對保護效果的說法 | 「只用 key 名稱就無法知道是哪個孩子的資料」 | **刪除**。改為明確說明：<br>• 不透明 ID **不能**防止 H2 下其他 Artifact 讀取學習紀錄、造句、學籍。<br>• 它只避免名字直接出現在儲存資料中。<br>• 從年級、教材、造句內容仍然可能推測出孩子。<br>• 不採用加密，因為金鑰也只能放在同一個分區 | DMS §0、§2.10；PLAN §0；MAP `kids.note` | — （說明性） |
| H2 殘留風險 | 只列「其他頁面讀得到」 | 風險表逐項說明不透明 ID「能做到／不能做到」什麼；是否接受殘留風險交由架構審查者決定（R-3） | DMS §2.10 | 探針判定後確認 |

### 6.2 舊資料歸屬確認（P0）

| 項目 | 修改前（草案 2） | 修改後（草案 3） | 文件章節 | 驗收測試 |
| --- | --- | --- | --- | --- |
| `g1` → Hannah、`g3` → Kyle | 常數 `LEGACY_KID_MAP`；確認畫面顯示「確認是 Hannah 的」 | 改名為 `PROPOSED_LEGACY_KID_MAP`，明確標為**只是提案**；確認畫面只顯示「一年級按鈕」，**不預先選取，也不顯示推定的孩子** | DMS §0、§2.1、§4.2；MAP `kids.proposedLegacyKidMap` | T-MIG-25 |
| 家長的選項 | 只能確認提案的孩子，或選「不確定」 | 每一筆可以選 Hannah、Kyle 或「不確定」；一個孩子在同一個 App、同一個學期最多接收一筆（不合併） | DMS §4.2 | T-MIG-22、T-MIG-23 |
| 是否允許重新指定（評估） | 不開放 | **建議允許**。如果不允許，孩子曾經用對方按鈕的 App 會永遠無法升級，或者被迫確認錯誤的歸屬。成本約 0.25 人日。由架構審查者確認（R-2） | DMS §4.2 評估表 | T-MIG-22 |
| 歸屬錯誤時的處理 | 只能「回到升級前」，會失去升級後在 v1 上的練習 | 新增「更正舊資料歸屬」（交換或移動），只搬移 `legacy`、`unmapped`、舊造句，**不動升級後的新練習**；星星依 `legacy.stars` 增減；先備份、寫日誌、可以回復。即使 R-2 決定不允許在確認時重新指定，這個功能仍然是歸屬錯誤時的處理方式 | DMS §5.2、§5.4 | T-MIG-26 |
| 學籍年級與孩子身分 | 學籍是常數，沒有確認步驟 | 學籍以孩子本人為準，和舊代號無關。升級確認第一步請家長確認「Hannah 一年級、Kyle 三年級」，不正確時 `onHold`（`enrollmentMismatch`）。重新指定舊資料時，學籍不變 | DMS §2.2、§4.2 | T-MIG-24、T-MIG-22 |
| 國語字的查表順序 | 依「被確認的孩子」決定 | 改為依**來源代號**決定，也就是當時按鈕出的教材。重新指定不會改變題目 ID | DMS §3.3；MAP `guoyuLookupBySourceCode` | T-MIG-04 |
| 選課 key、`kz:lastKid` | 直接轉成 `hannah`、`kyle` | 跟著該代號被家長指定的孩子；沒有指定時不使用或設為 `null` | DMS §3.1 | T-MIG-01、T-MIG-22 |
| 雙寫 | 一律雙寫 30 天 | 歸屬與提案不同時停用雙寫（`dualWrite = false`），避免退回舊版時一年級按鈕顯示另一個孩子的資料；由架構審查者確認（R-5） | DMS §5.1、§4.4 | T-MIG-22、T-RB-01 |
| 合併匯入的舊來源 | 依代號判斷「Kyle 已有紀錄，略過」 | 不依代號推定；新來源一律進入確認流程，並沿用「一個孩子最多一筆」的規則 | DMS §6.4 | T-BAK-14 |
| 未確認前不得執行移轉 | 已是如此 | 不變，並加上學籍確認作為前提：學籍確認加上每一筆都明確指定之後，才會寫入任何 V2 資料 | DMS §4.2、§4.3 | T-MIG-14、T-MIG-15、T-MIG-24 |
| 不變量 | I-7：`hannah` 只來自確認為 `hannah` 的來源；I-8 與原本的 v1 比較 | I-7：每份紀錄只來自指定給它的那一筆來源，每個孩子最多一筆。I-8：與**各自的來源**比較。I-5：不論是否重新指定，v1 key 都不變 | DMS §4.6 | T-MIG-01、T-MIG-03、T-MIG-22 |

### 6.3 待確認事項整理（P1）

| 修改前 | 修改後 |
| --- | --- |
| DMS §11 有 6 項、PLAN §10 有 8 項，編號不同 | 兩處改成**同一張表**，共 14 項：<br>• A 家長確認 5 項<br>• R 架構審查者確認 5 項<br>• E 執行規則 4 項（已有預設，不需要確認）<br>每一項都標明「最晚何時確認」 |

舊編號與新編號的對照：

| 舊（DMS §11） | 新 |
| --- | --- |
| #1 星星延續 | A-2 |
| #2 名字當 Kid ID | 由 R-1（不透明 ID 方案）與 R-3（H2 殘留風險）取代 |
| #3 造句全文 | A-3 |
| #4 Orphan 指定歸屬 | R-4 |
| #5 改成另一個孩子 | R-2 |
| #6 是否用過對方按鈕 | 併入 A-4（升級時逐筆指定） |
| PLAN #7 雙寫與保留期 | E-1 |
| PLAN #8 2-3 插入 | A-5 |
| 新增 | A-1 學籍、R-5 停用雙寫、E-2～E-4 |

### 6.4 修改範圍與檢查

| 項目 | 內容 |
| --- | --- |
| 修改的檔案 | `docs/DATA_MIGRATION_SPEC.md`、`docs/PHASE2_PLAN.md`、`docs/TEST_STRATEGY.md`（含 Fixture 規格）、`docs/migration/item-id-map-115-1.json`、本文件 |
| 沒有修改 | `apps/**`、`scripts/**`、所有教材與學習紀錄。沒有執行移轉，沒有發布 HTML |
| 對照表 | 題目 ID 與指紋沒有任何變動；再次用 commit `9dcf568` 重算 328 筆，全部一致。只更新了 `kids`、`enrollments`，並新增 `guoyuLookupBySourceCode` |
| 新增測試 | T-MIG-22～26、T-PRIV-01～02；Fixture F-18 |
| 修改的測試 | T-MIG-01、T-MIG-04、T-MIG-14、T-BAK-14、T-RB-01、TS §6.1 實機矩陣 |
| 一致性檢查 | 腳本確認以下各項：<br>• `hannah`、`kyle` 不再作為 ID 出現<br>• 舊待確認編號（#1～#8）已全部移除<br>• 所有 JSON 範例都能解析<br>• Record 範例與欄位表一致<br>• 所有引用的測試、Fixture、不變量、章節都存在<br>• DMS §11 與 PLAN §10 的待確認表完全相同<br>• 工時加總一致 |
| 工時 | 19.75–21.25 → **21.0–22.5 人日**（DMS §10 ＋1.0、TS §7 ＋0.25） |

### 6.5 待確認事項的決定紀錄（2026-12-15）

家長已逐項回覆 14 項。完整表格見 DMS §11 與 PLAN §10，兩處內容相同。

| # | 決定 | 對文件的影響 |
| --- | --- | --- |
| A-1 | Hannah 一年級、Kyle 三年級，正確 | 無需修改 |
| A-2 | **星星從 0 開始**（與原建議「延續」不同） | 已改寫以下各處：<br>• DMS §0、§2.7：`totals.stars` 在移轉時是 0；舊口徑檢視的 stars 改為 `legacy.stars + totals.stars`，只用於雙寫與驗證<br>• DMS §3.2、§4.6 I-1：`totals.stars = 0`<br>• DMS §5.4：更正歸屬時 `legacy.stars` 跟著搬<br>• DMS §9 驗收第 7 步<br>• TS 的 T-MIG-13、T-MIG-26、T-RULE-08：給星星的規則不變，孩子畫面的數字從 0 開始<br>• PLAN §0、§5 |
| A-3 | 造句保存全文 | 無需修改 |
| A-4 | 兩個孩子各用各的按鈕 | 提案對照應該就是實際歸屬；仍在升級畫面逐筆指定 |
| A-5 | 2-3 在 2-1 完成後就做 | 無需修改 |
| R-1～R-5 | 家長同意全部建議 | 待第三輪審查確認 |
| E-1～E-4 | 全部照預設 | 無需修改 |

**PLAN §5 的開始條件**：改為「R 類經第三輪審查確認」，因為 A 類已決定。

---

## 七、第三輪審查修正（2026-12-15）

本次修改的檔案：
- `docs/DATA_MIGRATION_SPEC.md`（草案 4）
- `docs/TEST_STRATEGY.md`（草案 4）
- `docs/PHASE2_PLAN.md`（草案 4）
- 本文件

`apps/**`、`scripts/**`、對照表 JSON、教材與學習紀錄都**沒有修改**。沒有執行移轉，也沒有發布 HTML。

### 7.1 P0：日誌復原依操作狀態判斷

| 項目 | 修改前（草案 3） | 修改後（草案 4） | 文件章節 | 驗收測試 |
| --- | --- | --- | --- | --- |
| 啟動復原的判斷依據 | 只看 `mig.state`：不是 `committed` 才回復；是 `committed` 就**直接刪除日誌** | 只看**日誌本身**的 `op` 與 `phase`，完全不看 `mig.state`：<br>• `phase = "applying"` → 一律回復<br>• `phase = "committed"` → 只刪除日誌 | DMS §4.3 第 0 步、§4.5「啟動時的復原」 | T-JNL-01、T-JNL-06、T-JNL-07 |
| 審查指出的情境：v2 已 committed，完整還原只完成部分 key 後中斷 | 日誌被刪除，資料停在一半 | 回復全部 entries：被覆寫的 key 改回、被刪除的 key 寫回、`mig` 回到原本的 `committed`、registry 移除本次加入的項目；讀回驗證後才刪除日誌 | DMS §4.5 範例、§6.4 | **T-JNL-01**（F-17 的每一個中斷點都跑一次） |
| 操作分類 | 日誌只有 `migrate`、`fullRestore`、`merge`；重設、更正、回到升級前沒有定義 | 七種操作：`migrate`、`fullRestore`、`merge`、`reset`、`correct`、`rollback`、`cleanupV1`。表格列出每種操作的 entries，以及必須最後寫入的 entry | DMS §4.5 操作表；§5.1、§5.2、§5.4、§6.4 引用 | T-JNL-01～05 |
| 提交與刪除日誌的順序 | 寫完 key → 寫 `mig` → 刪除日誌，沒有明確的提交點 | 六步執行順序：<br>1. 準備 entries<br>2. 寫日誌（`applying`）<br>3. 逐一套用並讀回<br>4. 全部重新驗證<br>5. 把 `phase` 改成 `committed` 並讀回（**提交點**）<br>6. 刪除日誌<br>`mig.state = committed` 只是 `migrate` 的一個 entry，不是提交點 | DMS §4.5「操作執行順序」 | T-JNL-06、T-JNL-07 |
| 回復後驗證 | 「回復完成後讀回驗證」 | 讀回**全部** entries 逐一驗證；不依賴 `applied` 計數。驗證失敗就進入**安全模式**：保留日誌、停止寫入，只允許備份與完整還原 | DMS §4.5「回復後的驗證」「安全模式」；§5.2 | T-JNL-08 |
| 日誌大小 | 存 `before` 與 `after` 全文 | `after` 改存 `afterSha256`，降低空間不足的風險；`null` 表示要刪除 | DMS §4.5 欄位表；§4.4 `sharedWrites` | T-SCHEMA-02（`journal.v2.json`） |
| 同時只有一份日誌 | 未規定 | 日誌存在時不能開始新操作 | DMS §4.5 | T-JNL-09 |
| merge、reset 中斷 | 沒有測試 | 補上測試，另外也補上更正歸屬、回到升級前、清除舊格式中斷的案例 | TS T-JNL | T-JNL-02、03、04、05 |
| 實機驗收 | 無 | 2-1 加入「完整還原中途關閉 App」的抽查 | PLAN §4 驗收第 8 步 | — |
| Fixture | F-17 只有 `writing`、`restoring` 兩種 | F-17 改為依 7 種 `op` 和每個中斷點用腳本產生，另外包含已提交未刪除、日誌無法解析兩種情況 | TS §1.2 | T-JNL-01～09 |

### 7.2 P1：T-PRIV-01 的檢查範圍

| 項目 | 修改前 | 修改後 | 文件章節 | 驗收測試 |
| --- | --- | --- | --- | --- |
| 檢查範圍 | 整份 localStorage 的 key 與值，以及整份備份檔都不得出現 Hannah、Kyle | 只檢查**身分相關欄位**：<br>• 所有 key 名稱<br>• registry、prefs、ui、mig 的完整內容<br>• rec 的 `kidId`、`appId`、`migration`<br>• 備份的中繼資料、`summary`、`keys` 的 key 名稱<br>**排除**孩子輸入的造句全文 | TS T-PRIV-01；DMS §0、§2.10、§6.2 | T-PRIV-01 |
| 不得修改使用者輸入 | 未規定 | 新增測試：含「Hannah 和 Kyle 去公園。」的造句，在 rec、雙寫的 v1 key 與備份中都逐位元組保持原樣 | TS T-PRIV-03；DMS §0、§2.10 | **T-PRIV-03** |

### 7.3 P1：`lastKidId` 的跨 App 衝突

| 項目 | 修改前 | 修改後 | 文件章節 | 驗收測試 |
| --- | --- | --- | --- | --- |
| 存放位置 | 共用的 `kla:v2:prefs.lastKidId` | 各 App 自己的 `kla:v2:ui:<app>.lastKidId`；prefs 移除這個欄位 | DMS §0、§2.5 | T-SCHEMA-02（`prefs` 不得有 `lastKidId`） |
| 舊 `kz:lastKid` 的轉換 | 轉成「本 App 被指定的 kidId」再寫入共用 prefs，所以後移轉的 App 會覆蓋先移轉的 | 每個 App 用**自己的** `mig.sources` 轉換，只寫入自己的 UI 設定；`kz:lastKid` 原字串不變；v2 不會寫回 `kz:lastKid` | DMS §3.1 | **T-MIG-27**（兩種移轉順序結果相同） |
| 移轉後的選擇 | 在一個 App 選孩子，會改到其他 App 下次開啟時的預設孩子 | 只影響自己的 App | DMS §2.5 | **T-ISO-05** |
| Fixture | 無 | 新增 F-19：共用的 `kz:lastKid = "g1"`，國語照提案指定、自然交換指定 | TS §1.2 | T-MIG-27 |

### 7.4 新增與修改的測試

| 類別 | 測試 |
| --- | --- |
| 新增 | T-JNL-01～09、T-MIG-27、T-ISO-05、T-PRIV-03；Fixture F-19；JSON Schema `ui.v2.json`、`prefs.v2.json`、`journal.v2.json` |
| 修改 | T-MIG-17、T-BAK-16（改用 F-17 的新分組）；T-PRIV-01（範圍）；T-SCHEMA-02（加入 ui、prefs、日誌）；Fixture F-17（改用腳本產生） |

### 7.5 工時與一致性

**工時**：21.0–22.5 → **21.75–23.25 人日**
- 2-1 的 `storage.js` 增加 0.25 人日（操作分類、提交點、安全模式）。
- TS 增加 T-JNL 0.5 人日。

**驗算**：DMS §10 8.75–10.25 ＋ TS §7 8.75 ＋ 2-1 開發 3.5 ＋ 2-3 0.75 ＝ PLAN 21.75–23.25。

**一致性檢查**：腳本重新檢查以下各項，全部通過：
- JSON 範例可以解析，包括新的日誌範例。
- Record 欄位與欄位表一致。
- 測試、Fixture、不變量、章節的引用都存在。
- 兩份文件的待確認表相同。
- 舊的 phase 名稱 `writing`、`restoring` 已經不再出現。
- 共用 prefs 的範例中沒有 `lastKidId`。

**R 類待確認事項**：R-1～R-5 狀態改為「待第四輪架構審查確認」。

---

## 八、第四輪審查修正（2026-12-15）

### 修改的檔案

| 檔案 | 狀態 |
| --- | --- |
| `docs/DATA_MIGRATION_SPEC.md` | 草案 5 |
| `docs/TEST_STRATEGY.md` | 草案 5 |
| `docs/PHASE2_PLAN.md` | 草案 5 |
| 本文件 | 更新 |
| `docs/schema/journal.v2.schema.json` | **新增** |
| `docs/schema/failure.v2.schema.json` | **新增** |
| `docs/schema/mig.v2.schema.json` | **新增** |

沒有修改：`apps/**`、`scripts/**`、對照表 JSON、教材與學習紀錄。沒有執行移轉，沒有發布 HTML。

### 8.1 P1：交易復原結果與失敗診斷紀錄分離

| # | 要求 | 修改前（草案 4） | 修改後（草案 5） | 文件章節 | 驗收測試 |
| --- | --- | --- | --- | --- | --- |
| 1 | 復原結果與診斷紀錄分離 | 復原後把失敗寫入以下三處，而這些 key 本身就可能是 entry：<br>• `mig.lastFailure`（migrate、correct、rollback）<br>• `backup.lastRestoreFailure`（fullRestore、merge）<br>• `ui.lastOpFailure`（reset、cleanupV1） | 三種寫法全部移除。失敗只寫入獨立的 `kla:v2:failure:<app>` | DMS §0、§4.5、§4.7 | T-JNL-10、11、14、15 |
| 2 | 評估 `kla:v2:failure:<app>` | — | **採用**。它永遠不會是任何交易的 entry；建立日誌時會檢查，schema 也禁止 | DMS §4.5、§4.7；`journal.v2.schema.json` 的 `entryKey` | T-JNL-15 |
| 3 | Schema、保存期限、覆寫規則 | — | **Schema**：`failure.v2.schema.json`<br>**保存**：最多 20 筆、180 天<br>**覆寫**：只能新增、依 `id`（日誌 nonce）更新同一筆，或填寫 `acknowledgedAt`；超過上限時先刪最舊的已確認紀錄<br>內容不含任何值、造句或名字 | DMS §4.7 | T-JNL-16、18；T-PRIV-01 |
| 4 | 備份、完整還原、合併匯入 | — | 不納入備份；完整還原與合併匯入都**不寫入、不刪除**；備份中如果出現，驗證時拒絕。Key Inventory 的類別改名為「復原與診斷」 | DMS §4.7、§6.1、§6.4 | T-BAK-15、T-BAK-18 |
| 5 | 不得覆蓋交易需要回復的資料 | 可能覆蓋 | failure key 只在 R2 驗證之後才寫入，而且只寫這一個 key。寫入失敗也不影響復原，只在畫面上提示 | DMS §4.5「復原順序」R1～R4 | T-JNL-17 |
| 6 | 復原後 entries 可以依 `before` 逐一驗證 | 驗證後又寫入 mig、backup、ui | 定義共通驗收條件 C1～C4。**（第五輪修正：「逐一等於 `before`」只適用於自有 key 與沒有外部修改的共用 key；有外部修改時依「回復目標」表，見 9.1）**測試在**刪除日誌之後**，用事先另存的日誌，逐一比對每個 entry 是否等於 `before` | TS T-JNL 共通條件 | T-JNL-01～06、10～16 |
| 7 | 同步四份文件 | — | 已更新 | — | 一致性腳本 |
| 8 | 更新 JSON Schema 與 T-JNL-01～09 | Schema 只有計畫，沒有檔案 | 新增 3 份 schema，並用 jsonschema 驗證 DMS 中的範例（日誌、failure、mig 都通過）。<br>反例會被拒絕：<br>• entries 含 failure key 的日誌<br>• `state = "failed"` 的 mig<br>• 含 `lastFailure` 的 mig<br>T-JNL-01～09 改用 C1～C4，移除舊的失敗位置 | `docs/schema/`；TS T-JNL、T-SCHEMA-02 | T-SCHEMA-02 |
| 9 | 七種操作一致 | 依操作寫到三個不同的 key | 七種操作，以及交易之外的失敗（準備失敗、寫日誌失敗、registry 重試失敗），都使用同一個 failure key、同一份 schema、同一個復原順序 R1～R4 | DMS §4.5、§4.7 | T-JNL-15（七種 op × 全部中斷點） |

### 8.2 連帶修正

| 項目 | 修改前 | 修改後 | 理由 |
| --- | --- | --- | --- |
| `mig.state = "failed"` | 移轉失敗時寫入 | **移除**；新增 `confirmed`，保存家長確認結果，作為 `migrate` 的 `before` | 寫入 `failed` 同樣會改動 entry。改用 `confirmed` 之後，失敗回復時家長的確認不會遺失 |
| 自動重試次數 | `mig.attempts` | 從 failure key 中相同 `confirmedAt` 的 `migrate` 失敗筆數計算；`mig.attempts` 只在提交時記錄 | 不需要在失敗時寫 mig |
| registry 重試失敗 | 記入 `mig.warnings` | 記入 failure key（`op = "registryMerge"`） | 同上 |
| prefs 被其他 App 改動 | 記在「失敗紀錄」，位置不明確 | 記在 failure key 的 `conflicts` | 同上 |
| 安全模式 | 停止寫入任何 key | 停止寫入交易資料；只允許寫 failure key，寫不進去也不影響 | 讓家長看得到原因 |

### 8.3 新增的驗收測試

| 審查要求的案例 | 測試 |
| --- | --- |
| 完整還原中斷，原本不存在 backup key | **T-JNL-10** |
| 完整還原中斷，原本已存在 backup key | **T-JNL-11** |
| 移轉中斷，原本不存在 mig key | **T-JNL-12** |
| 移轉中斷，原本已存在 mig key | **T-JNL-13** |
| 重設中斷，ui key 必須完整回復 | **T-JNL-14** |
| 復原完成後 failure 紀錄存在，而且所有原始 entries 仍符合回復前狀態 | **T-JNL-15**（七種 op × 全部中斷點） |

另外新增以下測試：

| 測試 | 內容 |
| --- | --- |
| T-JNL-16 | 復原時再次中斷，failure 紀錄不重複 |
| T-JNL-17 | failure key 寫不進去時，復原照常完成 |
| T-JNL-18 | 保存期限與覆寫規則 |
| T-BAK-18 | 備份與還原時不處理 failure key |

修改的測試：
- T-MIG-12、T-MIG-17、T-MIG-18
- T-JNL-01～09（改用共通條件 C1～C4）
- T-SCHEMA-02、T-PRIV-01（範圍加入 failure key）、T-BAK-15
- Fixture F-17（加入 backup、mig、ui、failure 存在與不存在的起始狀態）

### 8.4 工時與檢查

**工時**：21.75–23.25 → **22.25–23.75 人日**
- 2-1 的 `storage.js` 增加 0.25 人日。
- TS 的 T-JNL 增加 0.25 人日。

**驗算**：DMS §10 8.75–10.25 ＋ TS §7 9.0 ＋ 2-1 開發 3.75 ＋ 2-3 0.75 ＝ PLAN 22.25–23.75。

**檢查結果**：
- 一致性腳本全部通過。
- 3 份 schema 本身合法，DMS 範例全部通過驗證，3 個反例都被拒絕。
- 文件中已經沒有 `lastFailure`、`lastRestoreFailure`、`lastOpFailure`、`mig.warnings`（registry 用途），也沒有 `failed` 狀態。

---

## 九、第五輪審查修正（2026-12-15）

只處理審查列出的 1 項 P1、2 項 P2，不擴大範圍。

### 修改的檔案

| 檔案 | 狀態 |
| --- | --- |
| `docs/DATA_MIGRATION_SPEC.md` | 草案 6 |
| `docs/TEST_STRATEGY.md` | 草案 6 |
| `docs/PHASE2_PLAN.md` | 草案 6 |
| 本文件 | 更新 |
| `docs/schema/journal.v2.schema.json` | 修訂 |
| `docs/schema/failure.v2.schema.json` | 修訂 |

`mig.v2.schema.json`、`apps/**`、`scripts/**`、對照表都沒有修改。沒有執行移轉，沒有發布 HTML。

### 9.1 P1-01：C1、T-JNL-15 與共用 key 例外規則矛盾

| 項目 | 修改前（草案 5） | 修改後（草案 6） | 文件章節 | 驗收測試 |
| --- | --- | --- | --- | --- |
| 規則來源 | 三處各自描述：<br>• DMS §4.5 的回復規則表<br>• C1：「逐一等於 `before`，registry、prefs 依例外規則」<br>• T-JNL-15：「所有原始交易 entries 仍等於 `before`」 | 統一成 DMS §4.5 的**一張「回復目標」表**。R1 依它寫入、R2 依它驗證、C1 引用它，T-JNL-15 依 C1 判斷，不再各寫一套 | DMS §4.5；TS C1 | — |
| 自有 key | — | 一律逐位元組等於 `before`，沒有例外 | DMS §4.5 | T-JNL-15 |
| Registry | 「保留其他 App 的變更」，但驗證方式不明確 | 沒有外部修改：等於 `before`。有外部修改：本次 nonce 的路徑改回 `before` 的子值（原本就存在的）或移除（本次新增的），其他路徑等於 R1 開始時的觀察值，並記錄 `registryChangedByOther` | DMS §4.5 | **T-JNL-20**、T-MIG-18 |
| 共用值 | 只寫了 prefs | 範圍擴大為 prefs、`kz:*`、第十課的 `l10*`，因為這些在 H2 時都可能被其他 App 寫入。沒有外部修改：等於 `before`。有外部修改：保留 R1 開始時的觀察值，並記錄 `prefsChangedByOther` | DMS §4.5 | **T-JNL-19** |
| T-JNL-15 | 只跑沒有外部修改的情況 | 每個組合跑兩輪：沒有外部修改時全部等於 `before`；注入外部修改時依 C1 判斷 | TS T-JNL-15 | T-JNL-15 |
| 審查舉的例子（A 還原中、B 改了 prefs） | 規格保留 B 的值，測試卻要求等於 `before` | 規格與測試都是：保留 B 的新值、記錄衝突、A 的自有 key 全部等於 `before` | DMS §4.5；TS C1 | T-JNL-19 |
| 8.1 第 6 項 | 「逐一比對每個 entry 是否等於 `before`」 | 已加註更正，指向本節 | 本文件 §8.1 | — |

### 9.2 P2-01：日誌的跨欄位語意驗證

| 項目 | 修改前 | 修改後 | 文件章節 | 驗收測試 |
| --- | --- | --- | --- | --- |
| 驗證方式 | 只有 JSON Schema | **JSON Schema ＋ 執行時語意驗證**。建立日誌時檢查，啟動復原前（新增的 R0）也檢查 | DMS §4.5「日誌的語意驗證」 | — |
| `order` 與 entries 集合相同 | 沒有檢查 | J-1、J-2 | DMS §4.5 | **T-JNL-21、22、23** |
| 最後一個 entry 符合 op | 文件有寫，但沒有檢查 | J-3：依 op 檢查最後一個 key，以及它是寫入還是刪除 | DMS §4.5 | **T-JNL-24** |
| 其他規則 | — | J-4：key 必須屬於本 App。J-5：只有 registry 有 `registryAdds`。J-6：reset、cleanupV1 只能刪除，而且 cleanupV1 只能刪舊 key。J-7：`applied` 的範圍 | DMS §4.5 | **T-JNL-25** |
| 不合法時的處理 | — | **不回復任何 key**（無法確定 entries 是否完整，部分回復反而更亂），記 `journalInvalid`，進入安全模式，由家長用備份完整還原 | DMS §4.5 | T-JNL-21～25 |
| Schema 本身 | — | 加入能用 JSON Schema 表達的部分：<br>• registry 必須有 `registryAdds`，其他 entry 不得有<br>• reset、cleanupV1 只能刪除<br>• cleanupV1 只能刪舊 key<br>其餘規則在 `$comment` 註明由執行時驗證 | `journal.v2.schema.json` | T-SCHEMA-02 |

### 9.3 P2-02：failure 紀錄的欄位組合

| 項目 | 修改前 | 修改後 | 文件章節 | 驗收測試 |
| --- | --- | --- | --- | --- |
| 組合限制 | 各欄位只有 enum | DMS §4.7 新增組合表，schema 用 if/then 實作：<br>• 每個 `stage` 允許的 `op`、`result`、`cause`<br>• `registryMerge` 只能搭配 `sharedWrite`<br>• `confirmedAt` 只有 `migrate` 可以有值<br>• `invariantFailed` 只能在 migrate 的 prepare 階段<br>• `journal`、`prepare` 階段的計數必須是 0<br>`appliedCount ≤ entryCount` 無法用 schema 表達，由執行時驗證 | DMS §4.7；`failure.v2.schema.json` | **T-SCHEMA-03** |
| 新增的值 | — | `result = "journalInvalid"`（配合 9.2）；`op = "unknown"`，只能搭配 `journalUnreadable`，因為日誌無法解析時無法得知是哪種操作 | DMS §4.7 | T-SCHEMA-03 |

### 9.4 實際驗證（不只修改文字）

在工作環境中寫了一個暫時的語意驗證器（沒有提交，到 2-1 時正式實作在 `storage.js`），連同修訂後的 schema 一起測試：

| 檢查 | 結果 |
| --- | --- |
| 3 份 schema 本身合法；DMS 中的日誌、failure、mig 範例通過 schema 與語意驗證 | 通過 |
| 日誌反例：order 少一個、order 多一個不存在的 key、order 有重複、最後一個 entry 不符、其他 App 的 key、非 registry 有 `registryAdds`、reset 含寫入、`applied` 超過 | **8 個全部被拒絕**。其中「order 少一個」「order 多一個」「最後一個不符」「其他 App 的 key」「applied 超過」這 5 個能通過 JSON Schema，證明審查指出的「schema 不足以保證語意」是正確的，必須靠執行時驗證 |
| failure 反例：審查舉的 3 個組合，加上 journal 階段計數不為 0、invariantFailed 搭配非 migrate、unknown 搭配 rolledBack、transaction 搭配 notStarted | **7 個全部被拒絕** |
| failure 正例：migrate 填 confirmedAt、registryMerge 搭配 sharedWrite、unknown 搭配 journalUnreadable、journalInvalid | **4 個全部通過** |
| 跨文件一致性（測試編號、Fixture、章節引用、待確認表、工時） | 通過 |

### 9.5 新增與修改的測試

| 類別 | 測試 |
| --- | --- |
| 新增 | T-JNL-19（共用值被外部修改）、T-JNL-20（registry 被外部修改）、T-JNL-21～25（日誌語意不合法）、T-SCHEMA-03（failure 欄位組合） |
| 修改 | C1（引用回復目標表）、T-JNL-15（兩輪：有、無外部修改）、T-MIG-18（加入 prefs 外部修改）、F-17（加入語意不合法的日誌） |

### 9.6 工時

**工時**：22.25–23.75 → **22.75–24.25 人日**
- 2-1 的 `storage.js` 增加 0.25 人日（語意驗證器、failure 組合檢查）。
- TS 的 T-JNL 與 T-SCHEMA-03 增加 0.25 人日。

**驗算**：DMS §10 8.75–10.25 ＋ TS §7 9.25 ＋ 2-1 開發 4.0 ＋ 2-3 0.75 ＝ PLAN 22.75–24.25。

### 9.7 關於各批次能否開始

審查意見認為：
- 2-0（環境探針）和 2-3（橫向寫字 UX）不依賴本次修正的交易規格。
- 2-1、2-2 需要等最終審查。

本文件只記錄這個意見；是否開始 2-0 或 2-3，要等家長明確指示。

---

## 十、最終審查補正（2026-12-15）

只處理最終審查列出的 P1-01、P2-01，不擴大範圍。

### 修改的檔案

| 檔案 | 狀態 |
| --- | --- |
| `docs/DATA_MIGRATION_SPEC.md` | 草案 7：§4.5、§4.7、§8 |
| `docs/schema/failure.v2.schema.json` | 第 3 版 |
| `docs/TEST_STRATEGY.md` | 草案 7 |
| `docs/PHASE2_PLAN.md` | 草案 7：只更新版本與測試編號範圍 |
| 本文件 | 更新 |

`journal.v2.schema.json`、`mig.v2.schema.json`、`apps/**`、`scripts/**`、對照表都沒有修改。沒有執行移轉，沒有發布 HTML，沒有開始任何批次。

### 10.1 P1-01：`unknown` 與 `journalInvalid` 的組合

**問題**：草案 6 的 schema 規定 `op = "unknown"` 只能搭配 `journalUnreadable`。所以「日誌能解析，但 `op` 不合法」的情況，沒有任何合法的紀錄可以寫。

| 項目 | 修改前（草案 6） | 修改後（草案 7） | 文件章節 | 驗收測試 |
| --- | --- | --- | --- | --- |
| R0 的檢查步驟 | 只寫「語意驗證」 | 分三步：①解析成 JSON 物件 → ②`journal.v2.schema.json` → ③語意 J-1～J-7。任何一步不通過，都不回復、保留日誌、進入安全模式 | DMS §4.5 R0 | T-JNL-21～27 |
| `journalUnreadable` | 「日誌無法解析」，cause 沒有定義 | 第 ① 步失敗：不是合法 JSON，或解析結果不是物件。`cause = "journalParseError"`；`op` 一律 `unknown`；計數為 0 | DMS §4.5「日誌錯誤的分類」 | **T-JNL-27** |
| `journalInvalid` | 「語意驗證不通過」 | 第 ② 步失敗：`cause = "journalSchemaInvalid"`；`op` 合法就照記，不合法、不是字串或缺少時記 `unknown`。<br>第 ③ 步失敗：`cause = "journalSemanticInvalid"`；`op` 照記（此時一定合法） | 同上 | **T-JNL-26**、T-JNL-21～25 |
| 審查要求的組合 | 被 schema 拒絕 | `op = "unknown"`、`result = "journalInvalid"`、`cause = "journalSchemaInvalid"` **可以通過** | `failure.v2.schema.json` | T-SCHEMA-03 |
| schema 的組合約束 | `unknown` → 只能 `journalUnreadable` | • `unknown` → 只能 `journalUnreadable` 或 `journalInvalid`<br>• `journalUnreadable` → `op = "unknown"`、`cause = "journalParseError"`、計數為 0<br>• `journalInvalid` → cause 只能是兩種 invalid 之一<br>• `unknown` ＋ `journalInvalid` → cause 只能是 `journalSchemaInvalid`<br>• 三種新 cause 只能出現在對應的 result（反向約束） | DMS §4.7；`failure.v2.schema.json` | T-SCHEMA-03 |
| 不會部分回復 | T-JNL-21 只寫「不回復任何 key」 | T-JNL-21、26、27 都改成逐位元組比對：除了 failure key，**所有** localStorage key 都與注入前相同；而且保留日誌、進入安全模式 | TS | T-JNL-21、26、27 |
| T-JNL-08 | 同時涵蓋「回復失敗」和「無法解析」 | 只保留回復失敗；無法解析與不合法的情況改由 T-JNL-21～27 涵蓋 | TS | T-JNL-08 |

### 10.2 P2-01：第十課附帶 key 的外部修改

| 項目 | 修改前 | 修改後 | 驗收測試 |
| --- | --- | --- | --- |
| T-JNL-19 | 只有 prefs、`kz:theme` | 分兩組：<br>(a) prefs、`kz:theme`。<br>(b) 在**國語**執行（附帶 key 只在國語的 entries 中）：第十課試作版修改了 `l10-theme`、`l10v2-best-handwrite`，並新增 `l10v2-best-choose`；另外 `l10-voice` 沒有被修改，作為對照 | T-JNL-19 |
| 第十課新值保留 | — | 被修改或新增的 `l10*` 逐位元組等於 R1 開始時的新值；沒被修改的 `l10-voice` 等於 `before` | T-JNL-19 |
| 衝突資訊 | — | failure 紀錄的 `conflicts` 含 `prefsChangedByOther` | T-JNL-19 |
| 自有 key | — | rec、mig、ui、backup、`guoyu-nanyi3:*` 全部逐位元組等於 `before` | T-JNL-19 |

### 10.3 驗證結果

**failure schema 正反例**（工作環境中執行，腳本不提交）：

| 類別 | 案例 | 結果 |
| --- | --- | --- |
| 應拒絕（13 個） | 第五輪的 7 個<br>本次新增 6 個：<br>• `journalUnreadable` 搭配已知 `op`<br>• `journalUnreadable` 搭配非 parse 的 cause<br>• `journalUnreadable` 的計數不是 0<br>• `journalInvalid` 搭配 `interrupted`<br>• `unknown` ＋ `journalInvalid` ＋ `journalSemanticInvalid`<br>• `rolledBack` 搭配 `journalSchemaInvalid` | **全部拒絕** |
| 應通過（6 個） | • `migrate` 填 `confirmedAt`<br>• `registryMerge` 搭配 `sharedWrite`<br>• `unknown` ＋ `journalUnreadable` ＋ `journalParseError`<br>• **`unknown` ＋ `journalInvalid` ＋ `journalSchemaInvalid`**<br>• `fullRestore` ＋ `journalInvalid` ＋ `journalSchemaInvalid`<br>• `migrate` ＋ `journalInvalid` ＋ `journalSemanticInvalid` | **全部通過** |
| DMS 中的 failure 範例 | — | 通過 |

第五輪 9.4 中有兩個正例，在新規則下已經不合法：
- 「`unknown` 搭配 `journalUnreadable`」原本沒有指定 cause。
- 「`journalInvalid`」原本沿用 `interrupted`。

這兩個已改為有指定 cause 的版本，並重新執行，全部通過。

**其他檢查**：
- 日誌 schema 與語意驗證的 8 個反例重新執行，結果不變，全部拒絕。
- 3 份 schema 本身合法。
- 跨文件一致性檢查通過，涵蓋測試編號、Fixture、章節引用、待確認表、工時加總。

**工時**：這次只調整規則和測試案例，不影響估算，維持 **22.75–24.25 人日**。

