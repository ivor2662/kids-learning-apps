# 測試策略（Phase 2）

版本：草案 1　日期：2026-12-14　依據：commit `9dcf568` 的程式碼、[INDEPENDENT_REVIEW.md](INDEPENDENT_REVIEW.md)、[DATA_MIGRATION_SPEC.md](DATA_MIGRATION_SPEC.md)
狀態：**設計文件，尚未實作。**

## 0. 結論

- **測試涵蓋程度改用「測試案例清單的通過與失敗」來衡量**，不再用估算的百分比。第一階段文件裡寫的「約 40%」是估算，作廢。
- **「各 App 是不是不同網域」先用一個獨立的環境探針頁面實測**，在結果出來之前，任何設計都不以它為前提。探針是一個新的、獨立的頁面，**不修改任何 App 原始碼**。
- **Fixture 優先用「目前發布中的程式」實際操作產生**，確保格式與 iPad 上的資料一致；另外用手工建立的邊界案例補足。
- **自動化測試分三層**：Node 單元測試（移轉的核心邏輯）、Playwright Chromium 整合測試（本機每次跑）、Playwright WebKit（在 GitHub Actions 跑，比較接近 Safari）。三層都不能取代 iPad 實機測試。
- **實機測試分兩個環境**：Claude App 內建瀏覽器（孩子實際使用的環境，必測）和 iPad Safari（對照組，必測）。現有的 [TESTING.md](TESTING.md) 只寫 Safari，要改寫。

---

## 1. 設計方案

### 1.1 測試分層

| 層級 | 工具 | 執行環境 | 測什麼 | 什麼時候跑 |
| --- | --- | --- | --- | --- |
| L1 單元 | `node --test`（不需安裝套件） | 本機、CI | 移轉、ID 對照、不變量、備份編解碼、checksum | 每次 commit |
| L2 教材檢查 | `scripts/validate_content.py` | 本機、CI | 教材格式、ID 唯一、lock 檔、指紋、來源與版本 | 每次 build |
| L3 整合 | Playwright（Python）＋ Chromium | 本機、CI | 載入建置後的 HTML，預先放入 Fixture，操作後檢查 localStorage | 每次 build |
| L3W 整合（WebKit） | Playwright ＋ WebKit | GitHub Actions（ubuntu） | 與 L3 相同的案例，換 WebKit 引擎跑 | push 到 GitHub 時 |
| L4 iframe 模擬 | Playwright ＋ `tests/harness/frame.html` | 本機、CI | 把 App 放進有 sandbox 屬性的 iframe，模擬彈窗或下載被封鎖 | 每次 build |
| L5 環境探針 | 探針頁面（§3） | iPad 實機 | 網域、持久化、彈窗、下載、語音、Pencil | 每次 iPadOS 或 Claude App 大改版後跑一次 |
| L6 實機驗收 | 人工，依 §6 清單 | iPad：Claude App ＋ Safari | 交付前的最終確認 | 每次交付 |

**限制**：
- WebKit 不等於 iPad Safari，iPad Safari 也不等於 Claude App 的內建瀏覽器。L3W 和 L4 只能提早抓到問題，不能代替 L5、L6。
- 這個開發環境不能另外安裝 WebKit，所以 L3W 只在 GitHub Actions 執行。私人 repo 每月有 2,000 分鐘免費額度，估計每次約 5 分鐘，不會產生費用。

### 1.2 Fixture 設計

Fixture 存放在 `tests/fixtures/v1/<名稱>.json`，格式統一為「key → 原始字串」，與 localStorage 存的內容完全一樣：

```json
{ "_meta": { "source": "generated-from-9dcf568", "createdAt": "…", "description": "…" },
  "keys": { "ziran-kh3:115-1:g3": "{\"stars\":3,…}", "kz:theme": "dark" } }
```

| 編號 | 名稱 | 產生方式 | 內容 | 驗證重點 |
| --- | --- | --- | --- | --- |
| F-01 | `empty` | 手工 | 沒有任何 key | 第一次使用時不出錯，不建立多餘的紀錄 |
| F-02 | `typical` | **用 commit 9dcf568 的程式實際操作產生** | 兩個孩子、三個 App 各練數回合，包含答錯、看答案、閃卡「還不熟」、寫字自評、2 句造句、`kz:*` 設定 | 主要的移轉驗收基準 |
| F-03 | `guoyu-g1-mixed` | 產生後再手工補上 | `guoyu-nanyi3:115-1:g1` 同時有一上的字、三上的字（模擬第一版 App 的情況），以及「蛙」 | 國語的字對照規則 |
| F-04 | `legacy-lesson-key` | 手工 | 只有 `guoyu-nanyi3:lesson`，沒有 per-kid 的選課 key | 舊殘留 key 當成預設值 |
| F-05 | `corrupt` | 手工 | 一份進度是壞掉的 JSON、一份是 `null`、一份少了 `items` 欄位 | 不崩潰、原始字串保留、回報警告 |
| F-06 | `orphans` | 手工 | `ziran-kh3:115-1:g2`、`items` 裡有 `c9-0`、`chars` 裡有不在教材中的字 | 進 orphans 或 unmapped，數量守恆 |
| F-07 | `lesson10` | 產生 | 第十課所有 `l10-*` 與 `l10v2-*` key | 不移轉、不改動、會被備份 |
| F-08 | `half-migrated` | 手工 | 已寫了部分 v2 key，但沒有 `kla:v2:mig` 完成標記 | 重新移轉後結果正確 |
| F-09 | `migrated` | 由 F-02 跑移轉產生 | 完整的 v2 加 v1 | 冪等：再跑一次不變 |
| F-10 | `shared-partition` | 手工 | 同一份資料裡同時有國語、自然、社會的 key，以及 `kla:v2:registry` 已由其他 App 建立 | 模擬 H2 情境：registry 合併、不覆蓋 |
| F-11 | `near-quota` | 手工 | 1,000 筆 practiceLogs 加大量造句 | 保留規則、寫入失敗時的處理 |
| F-12 | `ipad-real`（之後才有） | R-4 上線後，由家長從 iPad 匯出的真實備份 | 真實資料 | 移轉在真實資料上也成立。**只存在本機，不 commit**，因為含孩子的造句 |

**F-02 的產生方式**：用 Playwright 開啟 `git show 9dcf568` 建置出來的 HTML，照固定劇本操作（固定亂數種子，把 `Math.random` 換成可重現的版本），結束後把 localStorage 全部匯出。劇本存成 `tests/fixtures/scripts/typical.py`，之後可以重新產生。

### 1.3 自動化測試案例

依 INDEPENDENT_REVIEW 要求的八類，加上回復測試和回歸測試。

**Migration（T-MIG）** — L1

| 編號 | 案例 | 預期 |
| --- | --- | --- |
| T-MIG-01 | F-02 移轉 | 不變量 I-1～I-7 全部成立 |
| T-MIG-02 | F-02 移轉兩次 | 兩次的輸出相同（忽略時間欄位）；I-6 |
| T-MIG-03 | F-02 移轉後降級 | 降級結果與原本的 v1 相同；I-8 |
| T-MIG-04 | F-03 | 一上的字歸到 `kx1a`，三上的字歸到 `ny3a`；`g1` 的「蛙」歸到 `kx1a`，`g3` 的「蛙」歸到 `ny3a` |
| T-MIG-05 | F-04 | 兩個孩子的 scope 都等於舊殘留 key 的值 |
| T-MIG-06 | F-05 | 不丟例外；壞掉的原始字串保留在快照裡；`mig.warnings` 有紀錄 |
| T-MIG-07 | F-06 | `g2` 進 orphans；`c9-0` 和不在教材中的字進 unmapped；I-3 數量守恆 |
| T-MIG-08 | F-07 | 所有 `l10*` key 一個位元組都沒變 |
| T-MIG-09 | F-08 | 重新移轉成功，結果與 F-02 直接移轉的結果相同 |
| T-MIG-10 | 教材指紋不一致 | 竄改一題教材後移轉：停止移轉、維持 v1、`mig.state = "blocked"` |
| T-MIG-11 | F-10 | `registry` 與 `prefs` 只補上缺的欄位，不覆蓋其他 App 已寫的內容 |
| T-MIG-12 | 第 7 步寫入失敗 | 模擬 `setItem` 丟出例外：本次寫入的 v2 key 被清掉，v1 完整，狀態是 `failed` |

**Storage Persistence（T-PERS）** — L3

| 編號 | 案例 | 預期 |
| --- | --- | --- |
| T-PERS-01 | 練一回合後重新載入頁面 | 星星、題目紀錄、log 都還在 |
| T-PERS-02 | `setItem` 被設成永遠失敗 | 畫面出現「紀錄沒有存到」提示，練習可以繼續，不崩潰 |
| T-PERS-03 | 寫入後讀回的內容不同（模擬儲存被竄改） | 視為寫入失敗，處理方式同 T-PERS-02 |

**Backup／Restore（T-BAK）** — L1 ＋ L3

| 編號 | 案例 | 預期 |
| --- | --- | --- |
| T-BAK-01 | F-02 匯出 → 清空 → 匯入 | 所有 key 的原始字串與匯出前完全相同 |
| T-BAK-02 | F-09（v2）同上 | 同上 |
| T-BAK-03 | 匯入格式錯誤的 JSON | 拒絕；現有資料不變 |
| T-BAK-04 | 匯入 checksum 不符的檔案 | 警告並要求家長再次確認；選擇取消時資料不變 |
| T-BAK-05 | 匯入其他 App 的備份（例如在國語匯入自然的備份） | 拒絕，提示這是哪一個 App 的備份 |
| T-BAK-06 | 匯入比 App 支援的版本還新的備份 | 拒絕 |
| T-BAK-07 | 還原前自動備份 | 還原之後，`kla:snap` 裡有還原前的完整資料 |
| T-BAK-08 | 還原寫到一半失敗 | 自動用快照寫回，資料等於還原前 |
| T-BAK-09 | 預覽 | 預覽顯示的孩子、題數、最後練習日，與備份內容一致 |
| T-BAK-10 | 複製文字 → 貼上還原 | 與檔案還原的結果相同 |
| T-BAK-11 | 匯入 v1 格式的備份到已經是 v2 的 App | 還原 v1 key，並重新移轉 |

**Kid Data Isolation（T-ISO）** — L3

| 編號 | 案例 | 預期 |
| --- | --- | --- |
| T-ISO-01 | `kid-01` 練一回合 | `kid-02` 的紀錄一個位元組都沒變 |
| T-ISO-02 | 切換孩子 | 星星、錯題、scope 都是各自的 |
| T-ISO-03 | 國語 `kid-01` | 出一上的題目和注音介面；`kid-02` 出三上的題目 |

**Item ID Stability（T-ID）** — L1 ＋ L2

| 編號 | 案例 | 預期 |
| --- | --- | --- |
| T-ID-01 | 所有教材的 ID 唯一 | 通過 |
| T-ID-02 | lock 檔中的每一個 ID 都還存在（或標成 retired） | 通過；刪除一個 ID 時 build 失敗 |
| T-ID-03 | 在單元中間插入一題 | 既有題目的 ID 不變；新題拿到新的流水號 |
| T-ID-04 | 修改題目文字但沒有在 lock 檔寫原因 | build 失敗 |
| T-ID-05 | 對照表的 216 筆指紋與目前教材一致 | 通過 |

**Correct／Wrong／Peek 規則（T-RULE）** — L3

| 編號 | 案例 | 預期 |
| --- | --- | --- |
| T-RULE-01 | 選擇題答對、沒看答案 | `correctCount + 1`、`stars + 1`、`auto.correct + 1` |
| T-RULE-02 | 看答案後才答對 | `peekCount + 1`、`peekCorrectCount + 1`；**`correctCount` 不變**；不給星星 |
| T-RULE-03 | 答錯 | `wrongCount + 1`；`wrongAt` 有值；`fixStreak = 0` |
| T-RULE-04 | 閃卡「記住了」／「還不熟」 | 只加 `selfKnownCount`／`selfWeakCount`，不影響 `auto`；「記住了」照現行規則給星星 |
| T-RULE-05 | 寫字自評 | 同上；看過範字的話另外加 `peekCount` |
| T-RULE-06 | 造句看範例 | 一句最多加一次 `peekCount`（維持現行規則） |

**Full Round（T-ROUND）** — L3

| 編號 | 案例 | 預期 |
| --- | --- | --- |
| T-ROUND-01 | 每個練習完整做完 10 題 | 進到結果頁；`rounds + 1`；新增一筆 `done: true` 的 log |
| T-ROUND-02 | 做到一半回首頁 | 作答過的題目有紀錄；log 記 `done: false`；`rounds` 不變 |
| T-ROUND-03 | 「錯的再練一次」 | 只出現上一回合答錯的題目 |

**Reset Scope（T-RESET）** — L3 ＋ L4

| 編號 | 案例 | 預期 |
| --- | --- | --- |
| T-RESET-01 | 重設 `kid-01` | 只清除 `kid-01` 在這個 App、這個學期的紀錄 |
| T-RESET-02 | 重設前自動快照 | `kla:snap` 裡有重設前的資料 |
| T-RESET-03 | 在禁止彈窗的 iframe 中重設 | 使用頁面內的確認視窗，可以正常完成；不依賴 `confirm()` |

**Rollback（T-RB）** — L1 ＋ L3

| 編號 | 案例 | 預期 |
| --- | --- | --- |
| T-RB-01 | 雙寫期間用 commit 9dcf568 的舊程式開啟 | 舊程式讀到最新的練習數字（雙寫生效） |
| T-RB-02 | 「回到移轉前」 | v1 等於快照；v2 紀錄被刪除；`mig.state = "rolledBack"` |
| T-RB-03 | 回到移轉前之後再移轉 | 結果等同第一次移轉 |

**回歸（T-REG）** — L3

| 編號 | 案例 | 預期 |
| --- | --- | --- |
| T-REG-01 | 既有的 `smoke_test.py` | 全部通過 |
| T-REG-02 | 每個畫面與 commit 9dcf568 截圖比對 | 除了家長檢視新增的區塊，像素差異 < 0.5% |
| T-REG-03 | 各練習的題目、選項、答案 | 與 commit 9dcf568 的 DATA 完全相同；保證教材沒有被改 |

**iframe 模擬（T-ENV）** — L4

| 編號 | 案例 | 預期 |
| --- | --- | --- |
| T-ENV-01 | `sandbox="allow-scripts allow-same-origin"`（沒有 allow-modals、allow-downloads） | 備份可以改用「複製文字」完成；重設與還原的確認都能用 |
| T-ENV-02 | localStorage 被封鎖（存取時丟出例外） | 顯示「這個環境無法保存紀錄」，練習仍然可以進行 |

### 1.4 測試報告

`scripts/run_tests.py` 依序執行 L1 → L2 → L3（WebKit 在 CI 執行），輸出 `test-output/report.md`，內容包含：

- 每個案例的通過或失敗、所用時間
- 失敗時的截圖路徑
- 使用的 Fixture 和 build 的 commit

每次交付時把這份報告附在 PR 裡。**以案例清單的通過數為準**，不另外計算覆蓋率百分比。

---

## 2. 修改範圍

| 檔案 | 類型 |
| --- | --- |
| `tests/unit/*.test.mjs` | 新增：L1 |
| `tests/fixtures/v1/*.json`、`tests/fixtures/scripts/*.py` | 新增：Fixture 與產生劇本 |
| `tests/integration/*.py` | 新增：L3、L4 |
| `tests/harness/frame.html` | 新增：iframe 模擬頁 |
| `scripts/validate_content.py`、`scripts/run_tests.py` | 新增 |
| `.github/workflows/test.yml` | 新增：CI，含 WebKit |
| `tools/env-probe/probe.html` | 新增：環境探針，獨立頁面 |
| `docs/TESTING.md` | 改寫：分成 Claude App 與 Safari 兩欄 |
| `scripts/smoke_test.py` | 保留，納入 T-REG-01 |
| `apps/*` | **不修改**。測試只從外部載入建置後的 HTML |

---

## 3. 環境探針：驗證「不同 Origin」的假設

### 3.1 為什麼要驗證

第一階段文件寫「每個 Claude 頁面是獨立的網域」，依據的是發布工具的說明，**並沒有在孩子實際使用的環境驗證過**。INDEPENDENT_REVIEW 指出，網址都是 `claude.ai/artifact/...`，不同路徑不代表不同 origin，實際隔離方式取決於頁面是否放在 iframe、iframe 的來源，以及瀏覽器的儲存分區規則。

這個答案會影響三件事：

- `kz:*` 和 `kla:v2:registry` 到底有沒有共用。
- 跨科目的家長儀表板能不能直接讀取其他科目的資料。
- 其他 Artifact 能不能讀到孩子的資料（隱私）。

### 3.2 探針頁面規格

這是一個**新的、獨立的頁面**，放在 `tools/env-probe/probe.html`，用同樣的方式發布成 **兩個** Claude 頁面（探針 A、探針 B）。它不讀取也不顯示任何 key 的內容，只統計 key 的名稱和數量。

| 檢查項目 | 做法 | 回答的問題 |
| --- | --- | --- |
| Origin | 顯示 `location.origin`、`window.top === window`、`location.ancestorOrigins`、`document.referrer` 的 origin | 頁面在哪個 origin、是不是在 iframe 裡 |
| 看得到國語、自然、社會的 key 嗎 | 數 `guoyu-nanyi3:`、`ziran-kh3:`、`shehui-kh3:`、`kz:`、`l10`、`kla:` 開頭的 key 各有幾個；**只顯示數量和 key 名稱，不顯示內容** | 探針與 App 是否在同一個儲存分區 |
| 其他 key | 只顯示「其他 key：N 個」，不列名稱 | 是否與其他 Artifact 共用（隱私） |
| 探針 A、B 互看 | 各自寫入 `kla:probe:<A或B>` = 開啟時間；顯示看到幾個對方的標記 | 不同 Artifact 是否互相可見 |
| 持久化 | 每次開啟在 `kla:probe:<A或B>:visits` 加一筆時間，顯示歷史 | 關閉後、隔天、8 天後資料是否還在 |
| 儲存配額 | `navigator.storage.estimate()`、`navigator.storage.persisted()` | 可用空間、是否會被系統清除 |
| `alert`、`confirm`、`prompt` | 呼叫後計時：50 ms 內就返回而且沒有跳出視窗，判定為被封鎖 | 家長重設能不能用 `confirm()` |
| 下載 | 用 Blob 產生下載連結，請家長回報是否出現存檔畫面 | 備份能不能直接存檔 |
| 分享 | `navigator.canShare({ files })`，按下後呼叫 `navigator.share` | 能不能用分享選單存到「檔案」App |
| 選檔 | `<input type=file>`，選檔後顯示檔名與大小 | 還原能不能選檔 |
| 剪貼簿 | `navigator.clipboard.writeText`／`readText` | 「複製備份文字」能不能用 |
| 語音 | 列出 `zh-TW` 的語音清單，有試聽按鈕 | 能不能用加強版語音 |
| Pencil | 一塊測試區，顯示 `touchType`、`force`、`pointerType`、`pressure` | 觸控筆模式能不能用 |
| 視窗尺寸 | 直向、橫向的 `innerHeight` 與 `visualViewport.height` | Claude App 工具列佔多少高度（影響 U-6 橫向版面） |
| 報告 | 「複製報告」按鈕，產生一段純文字，請家長貼回對話 | |

探針不連任何網路。

### 3.3 執行步驟（家長操作，約 20 分鐘，分三天看結果）

| 天數 | 步驟 |
| --- | --- |
| 第 0 天 | 1. 在 **Claude App** 開探針 A → 複製報告。2. 開探針 B → 複製報告。3. 在 **iPad Safari** 登入 claude.ai，開探針 A、B → 各自複製報告。4. 在兩個環境都測一次下載、分享、選檔、語音、Pencil、彈窗。 |
| 第 1 天 | 在兩個環境再開一次探針 A，確認第 0 天的造訪紀錄還在。 |
| 第 8 天 | 中間 7 天**都不要開探針 A**，第 8 天在兩個環境再開一次探針 A。造訪紀錄還在，表示這個環境沒有 7 天清除；不在，就確認有清除。不論結果如何，備份還原都是必要功能。 |

### 3.4 怎麼解讀結果

| 觀察結果 | 結論 | 對設計的影響 |
| --- | --- | --- |
| 探針 A、B 的 origin 不同；B 看不到 A 的標記；探針看不到任何 App 的 key | **H1：每個 Artifact 獨立隔離** | `kz:*` 實際上沒有共用；跨科儀表板只能靠匯入備份（R-9 方案 B） |
| A、B 的 origin 相同；B 看得到 A；探針看得到國語、自然、社會的 key | **H2：所有 Artifact 共用一個分區** | registry、prefs 真的會共用，必須用合併方式寫入（T-MIG-11）；跨科儀表板可以直接讀取；**其他 Artifact 也看得到孩子的紀錄** → 加強 §2.6 的隱私提醒 |
| Claude App 的結果與 Safari 不同（例如 Safari 看不到 App 的 key） | **H3：依瀏覽環境分區** | 確認孩子的資料只在 Claude App 裡；在 TESTING.md 加註「不要在 Safari 開啟 App，否則會是空白的紀錄」 |
| 第 8 天造訪紀錄不見了 | 這個環境會清除資料 | 備份提醒的天數從 14 天縮短到 5 天 |

不論是哪一種情況，DATA_MIGRATION_SPEC.md 的移轉方式都適用，因為 key 都有 App 前綴，而且只用固定清單讀取。

---

## 4. 舊資料相容方式

- 所有測試只從外部注入 Fixture、讀取結果，不修改 App。
- F-02 用 commit `9dcf568` 的程式產生，所以測試的是**真正的舊格式**，不是依文件想像出來的格式。
- T-REG-03 保證教材題目在整個 Phase 2 中沒有被修改。
- T-RB-01 保證雙寫期間，退回舊版程式仍然讀得到最新資料。

## 5. 失敗復原方式

| 情況 | 處理 |
| --- | --- |
| L1～L4 有任何一項失敗 | 不發布。PR 不可合併 |
| WebKit（L3W）失敗但 Chromium 通過 | 不發布。先在 iPad 用探針確認是不是 WebKit 特有的問題 |
| 發布後實機驗收（L6）失敗 | 把 Artifact 退回上一版（發布工具保留版本紀錄）。資料面依 DATA_MIGRATION_SPEC.md §5.2 處理 |
| 測試本身有誤（誤報） | 修正測試要另外 commit，並在 PR 說明原因；不可以為了讓測試通過而放寬不變量 |

## 6. iPad 實機驗收條件

### 6.1 兩個環境的測試矩陣

**Claude App** 是孩子實際使用的環境，必須全部通過。**Safari** 作為對照，結果不同時要記錄並評估影響，不擋交付，但「資料持久化」與「備份還原」兩項例外。

| 測試項目 | 怎麼測 | 通過條件 | Claude App | Safari |
| --- | --- | --- | --- | --- |
| localStorage 可用 | 探針 | 可以讀寫 | 必測、必過 | 必測、必過 |
| 資料持久化 | 練一回合 → 完全關閉 App → 重開 | 紀錄還在 | 必測、必過 | 必測、必過 |
| 第 8 天持久化 | 探針 §3.3 | 記錄結果 | 必測 | 必測 |
| 不同 Artifact 可見性 | 探針 A、B | 記錄是 H1、H2 或 H3 | 必測 | 必測 |
| 檔案下載 | 家長檢視「備份成檔案」 | 出現存檔畫面，或明確提示改用複製 | 必測 | 必測 |
| 檔案匯入 | 家長檢視「從檔案還原」 | 可以選到剛才的備份檔 | 必測 | 必測 |
| 複製／貼上備份 | 複製 → 清除 → 貼上還原 | 資料一致 | 必測、必過 | 必測、必過 |
| alert／confirm | 探針、家長重設 | 記錄結果；重設不依賴 `confirm()` 也能完成 | 必測、必過 | 必測 |
| 語音 | 國語「唸這個字」 | 有聲音；記錄是不是加強版 | 必測 | 必測 |
| Apple Pencil | 寫字、觸控筆模式 | 手掌不會畫出線；筆壓有變化 | 必測、必過 | 必測 |
| 橫向版面 | 橫向進寫字練習 | 不捲動也按得到「看答案」（U-6 完成後） | 必測 | 必測 |

### 6.2 每次交付的通用條件

1. 在 Claude App 中，先用備份功能匯出現有資料（R-4 上線前，改用探針確認 key 數量）。
2. 安裝新版後，家長檢視的數字與步驟 1 截圖一致。
3. 兩個孩子各練一回合，關閉 App 再開，紀錄都在而且沒有互相影響。
4. 依該次交付的功能，跑完 §6.1 相關的項目。
5. 把結果填進 `docs/TESTING.md` 的紀錄表，附上 Claude App 版本與 iPadOS 版本。

## 7. 預估工時

| 項目 | 人日 |
| --- | --- |
| 環境探針頁面（§3） | 0.75 |
| Fixture 產生劇本與 F-01～F-11 | 1–1.25 |
| L1 單元測試框架（移轉案例本身列在 DATA_MIGRATION_SPEC §9） | 0.25 |
| L2 教材檢查 | 0.75 |
| L3 整合測試：T-PERS、T-ISO、T-RULE、T-ROUND、T-RESET | 1.5 |
| L3 備份測試 T-BAK | 0.5 |
| L4 iframe 模擬 | 0.5 |
| CI（含 WebKit）與 `run_tests.py` 測試報告 | 0.5 |
| T-REG 截圖基準 | 0.5 |
| 改寫 TESTING.md | 0.25 |
| **合計** | **6.5–6.75** |

不含家長實機時間：探針約 20 分鐘，分三天；每次交付約 30–45 分鐘。已乘 1.5 倍風險係數。
