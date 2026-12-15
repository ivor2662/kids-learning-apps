# 米粒學堂 V2 — 開發交接說明

| 項目 | 內容 |
| --- | --- |
| 日期 | 2026-12-16 |
| 交出 | Claude（原開發者，改任獨立審查者） |
| 接手 | ChatGPT Codex（Tech Lead／Developer／QA） |
| 決策與授權 | Ivor（Product Owner） |
| 交接時的分支 | `v2-spike`，commit `91d9b40` |

## 1. 角色分工

| 角色 | 負責人 | 職責 |
| --- | --- | --- |
| Product Owner | Ivor | 需求決策、功能驗收、合併與發布授權、iPad 實機測試 |
| Tech Lead／Developer／QA | Codex | 程式開發、自動化測試、Commit／Push／PR、文件更新 |
| 獨立審查者 | Claude | 架構審查、Code Review、風險分析 |
| Artifact 發布 | Claude（或 Ivor 手動） | 把建置好的 HTML 發布到 Claude artifact；每次發布前需 Ivor 授權 |

審查交接靠 Ivor 轉達：告訴 Claude「審 PR #N」，Claude 讀 GitHub 上的 PR 後在對話中回覆審查結果。GitHub 正式 Review 可能因權限無法送出。

## 2. 現況

| 階段 | 狀態 |
| --- | --- |
| 0 架構與規格設計 | 🟢 完成，PR #1 已合併（`d31ca10`），文件 v0.3.1 |
| 1 技術驗證 | 🟡 開發端完成，iPad 實機待測 |
| 2–7 | 🔵 未開始 |

### 2.1 必讀文件（`main`）

1. `docs/V2_PRODUCT_SPEC.md`：P0／P1／P2 定義、教材來源與著作權規則（§6）。
2. `docs/V2_ARCHITECTURE.md`：D1–D11、目錄結構、Lock 流程（§6.3）、寫字板規格（§4.6）。
3. `docs/V2_QUESTION_SCHEMA.md`：ID 規則、配對計分（§5.3）。
4. `docs/V2_UI_FLOW.md`：畫面與優先級。
5. `docs/V2_ROADMAP.md`：階段 0–7、技術驗證 11 項的通過標準與失敗處理。
6. `docs/V2_SPIKE_REPORT.md`（在 `v2-spike`）：階段 1 結果。

### 2.2 階段 1 已完成

- `v2/spike/`：丟棄式驗證程式，說明見 `v2/spike/README.md`。
  - `scripts/build.mjs`：esbuild（target es2020）打包、四科規模假資料、正楷體子集、組成單一 HTML。
  - `scripts/font_subset.py`：沿用 V1 規則（保留注音與 `vert`／`vrt2`，排除 emoji 字元）。
  - `scripts/e2e.py`：Chromium 自動化測試，21／21 通過。
- 已確認結論：
  - #1 檔案大小：2.97 MB（3,252 字、1,500 題），通過，維持一學期一個 HTML。
  - #10：WebKit 無法安裝（`cdn.playwright.dev` 被環境網路設定擋住），已改用 Chromium。
  - 平台規則影響三處設計：頁面自己發起的下載被擋、hash 只傳 `#名稱`、不可用 `alert`／`confirm`（見報告 §3.3）。

### 2.3 階段 1 未完成

| 項目 | 需要誰 | 說明 |
| --- | --- | --- |
| #1 開啟速度、#2–#9、#11 的實機結果 | Ivor | 兩個測試頁，Safari 與 Claude App 各測一次 |
| #2c 更新版本後資料還在 | Claude 發布 ＋ Ivor 測試 | 需在 Ivor 完成第一輪後，發布新版本到同一網址 |
| 把實機結果寫入 `V2_SPIKE_REPORT.md` §4 | Codex | Ivor 提供「複製測試結果」的 JSON |
| 依結果修改設計文件 | Codex 提案 → Claude 審查 → Ivor 核可 | 報告 §5 列出可能修改處 |
| 階段 1 的 PR | Codex | `v2-spike` → `main` |

## 3. 測試頁

| 頁面 | 網址 | artifact slug |
| --- | --- | --- |
| 驗證 1：大小與開啟速度 | https://claude.ai/artifact/9Z1cokTRG75Kuu2N9v8ZER | `45414a55-d87f-40ba-bcde-63a349ae31b2` |
| 驗證 2：iPad 功能 | https://claude.ai/artifact/KsWNBGUXTVkjeEpxLtwupU | `98d1c801-df37-4123-9bdb-a534de6ae3d1` |

- 兩頁內容分別為 `v2/spike/dist/spike-size.html` 與 `dist/spike-tools.html` 的建置結果（建置時版本標記 `d31ca10`）。
- 驗證 1 宣告了 `db` 能力；驗證 2 宣告了 `db` 與 `downloads` 能力。
- 「上傳結果給 Claude」把結果存在 artifact 的雲端資料（`results/<頁面>-<環境>`），**只有 Claude 讀得到**。Codex 請向 Ivor 索取「複製測試結果」的 JSON。

## 4. 發布限制（重要）

孩子在 **Claude App** 內開啟 App，正式版與測試頁都必須是 Claude artifact：

- Codex 無法發布或更新 artifact。流程：Codex 在 PR 中提供建置好的 HTML（或建置指令與 commit）→ Ivor 授權 → Claude 發布到指定的 artifact。
- 更新既有頁面時要發布到**同一個 artifact**，孩子的 localStorage 才會保留。
- 不要用其他網站代替測試：localStorage、下載、hash 等行為與 Claude App 不同，結果不能互相代替。
- artifact 頁面的平台規則（sandbox、CSP、只能內嵌資源、下載需宣告能力）會限制正式版設計，開發時以 `V2_SPIKE_REPORT.md` §3.3 為準。

## 5. 開發約定（摘要）

- V1 的 `apps/`、`scripts/` 不動；V2 程式在 `v2/`。
- 每個階段一個分支、一個 PR；合併與發布都要 Ivor 明確授權。
- 架構或格式有變更：先改 `docs/V2_*.md`，審查通過後再改程式。
- `content/ids.lock.json` 只能由 `npm run update-lock` 修改，validate／build／CI 只讀。
- 公開 repo：不放課本掃描、照片、照抄內容；不放孩子真實姓名或個人資料。
- 正楷體缺字（例如 ①）不能出現在畫面上。
- 寫字板依架構 §4.6（Pointer Events、`pointerType === "pen"`），預設不加 `touchmove` 備援。

## 6. 開發環境備註

- 字型：`npm run fetch-font` 從 npm registry 下載 `@fontpkg/tw-kai@98.1.0`（約 32 MB，不進 Git）。
- Python 需要 `fonttools`、`brotli`（woff2 輸出必需）、`playwright`。
- 建置約 15 秒（字型子集佔大部分）。
