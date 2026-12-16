# M1 唯讀環境盤點報告

| 項目 | 內容 |
| --- | --- |
| 任務 | [MILI-M1-001](tasks/MILI-M1-001.md) |
| 狀態 | 部分完成：Claude 可查的部分已完成；Ivor 確認項、Muse 與 ChatGPT 的自行回報待補 |
| 盤點基準 | `main` @ `a8ab5b5bfa0ef44dd83c1dd80b8c8b4ba7f5f0fd` |
| 查詢日期 | 2026-12-16（UTC+8），各項另註時間 |
| 撰寫者 | claude |

> 本報告只記錄唯讀查詢結果，沒有建立 Token、帳號、GitHub App，沒有安裝 MCP，也沒有修改任何 repo 設定。依任務檔的「資料處理規則」，報告中沒有 email、Token、截圖或帳號數字 ID；GitHub 帳號名稱只使用已公開出現在本 repo 網址、PR 或 commit 紀錄中的 login。

標記說明：**已核對**＝Claude 以唯讀 API 或 git 實際查得；**自行回報未核對**＝該 Agent 自己回報、未經交叉核對；**無法確認**＝目前沒有可用的查詢途徑；**待回報**＝尚未收到。

## 0. 重點發現

| # | 發現 | 影響 | 標記 |
| --- | --- | --- | --- |
| 1 | `main` **沒有分支保護，也沒有 Ruleset**：branches API 顯示 11 條分支全部 `protected=false`；`rules/branches/main` 與 Rulesets 皆為空清單 | 任何持有寫入權限的憑證都能直接推送 `main`、force push 或刪除分支；目前只靠規則遵守 | 已核對 |
| 2 | **GitHub Pages 已啟用**（`has_pages: true`），`pages-build-deployment` 於 2026-12-16 01:08 從 `gh-pages` 建置成功；`gh-pages` 內容為 V2 驗證頁（`v2/spike/`） | repo 公開，Pages 網站很可能也是公開的；此發布是否經授權仍未確認（見 STATUS.md 待決 3） | 已核對（建置紀錄）；網站可達性無法確認 |
| 3 | 至少兩個 Agent 共用 `ivor2662`：PR #4、#5 的 4 份 ChatGPT Review 由 `ivor2662` 送出；PR #2、#3 由 `ivor2662` 開立 | GitHub 操作者無法分辨 Ivor 本人與 Agent | 已核對（操作者紀錄） |
| 4 | Commit 作者欄位**不能**用來分辨作者：PR #2 的 10 個 commit 混有 Claude 與其他 Agent 的工作，但作者全部是 `ivor2662`，且沒有 `Agent:` trailer；PR #4 的 9 個 commit 是 Claude 寫的，作者也是 `ivor2662` | 歷史紀錄中的作者歸屬只能靠 trailer 與交接紀錄推估 | 已核對 |
| 5 | Claude 的憑證屬於 **integration**（GitHub 回應「Resource not accessible by integration」），對應帳號 `ivorchen-cyber` | Claude 已經與 `ivor2662` 分開，但 `ivorchen-cyber` 是否只供 Claude 使用未知 | 已核對（帳號）；憑證類型為依錯誤訊息的推論 |
| 6 | GitHub 條款：一人除個人帳號外，最多只能再維護**一個**免費機器帳號 | 無法替三個 Agent 各開一個免費機器帳號 | 已核對（官方條款） |
| 7 | 細粒度 Token 不能讓使用者取得額外能力，代表它以建立者的身分運作 | 在 `ivor2662` 上替各 Agent 各建 Token，**不能**達成身分隔離 | 已核對（官方文件） |
| 8 | Rulesets 在 GitHub Free 的公開 repo 可用 | 本 repo（公開、個人帳號）可以設定 `main` 保護 | 已核對（官方文件） |

## 1. GitHub 設定現況

查詢時間：2026-12-16 17:57。方法：GitHub REST API（GET），憑證為 Claude 的 integration。

### 1.1 Claude 可查得的設定

| 設定 | 結果 | 標記 |
| --- | --- | --- |
| 可見度 | public | 已核對 |
| 擁有者類型 | 個人帳號（User） | 已核對 |
| 預設分支 | `main` | 已核對 |
| `main` 分支保護 | `protected=false`（branches API）；傳統保護 API 回「Resource not accessible by integration」 | 已核對（旗標）；細節無法讀取 |
| Rulesets | 無（`rulesets`、`rules/branches/main` 皆為空清單） | 已核對 |
| 其他 10 條分支 | 全部 `protected=false` | 已核對 |
| Pages | 已啟用；最近一次從 `gh-pages` 建置成功（2026-12-16 01:08） | 已核對 |
| 合併方式 | merge commit、squash、rebase 皆允許；auto-merge 關閉；合併後不自動刪分支 | 已核對 |
| Issues／Wiki／Projects | 皆啟用 | 已核對 |
| Fork | 允許 | 已核對 |
| Web commit sign-off | 不要求 | 已核對 |
| Workflows | `test`（`.github/workflows/test.yml`）、`V2 spike regression`（`v2-spike.yml`，來自 PR #2 分支）、`pages-build-deployment`；皆為 active | 已核對 |

### 1.2 需要 Ivor 在設定頁確認（Claude 無法讀取）

以下端點被 Claude 工作環境的 proxy 擋下（「not permitted through this proxy」），不代表 GitHub 上的實際設定，需 Ivor 本人查看後以去識別化文字提供：

| # | 項目 | 設定頁位置 | 請提供 |
| --- | --- | --- | --- |
| 1-a | 協作者 | Settings → Collaborators | 人數與各自權限等級（不需帳號名稱） |
| 1-b | 已安裝的 GitHub App 與授權的 OAuth App | 個人 Settings → Applications | 名稱與可存取範圍（全部 repo 或指定 repo） |
| 1-c | Actions 權限 | Settings → Actions → General | 允許的 Actions 範圍、`GITHUB_TOKEN` 預設權限（read 或 read/write） |
| 1-d | Pages | Settings → Pages | 來源分支、網址是否可公開開啟、是否要保留 |
| 1-e | Secrets 與 Deploy keys | Settings → Secrets、Deploy keys | 只需數量，不要名稱以外的內容 |
| 1-f | 分支保護 | Settings → Branches、Rules | 確認是否確實沒有任何規則（與 1.1 交叉核對） |
| 1-g | `ivorchen-cyber` 帳號 | — | 由誰擁有、除了 Claude 是否還有其他人或 Agent 使用 |

## 2. 各 Agent 的 GitHub 存取方式

### 2.1 Claude

| 項目 | 結果 | 標記 |
| --- | --- | --- |
| 產品 | Claude（claude.ai 的工作環境，附加本 repo） | 已核對 |
| 連線方式 | `gh` CLI 2.89.0 與 git over HTTPS，經工作環境的 proxy；憑證由環境變數提供，Claude 看不到憑證內容 | 已核對 |
| 憑證身分 | `GET /user` 回 `ivorchen-cyber`；錯誤訊息顯示為 integration | 已核對（帳號）；類型為推論 |
| GitHub 操作者 | PR #1、#4、#5 的開立者為 `ivorchen-cyber` | 已核對 |
| Commit 作者／提交者 | 可自行設定。PR #1–#4 期間設為 `ivor2662` 名稱（錯誤做法，已停止）；自 `521160e` 起為 `ivorchen-cyber (Claude)`，GitHub 關聯到 `ivorchen-cyber` | 已核對 |
| 已實際成功的操作 | 讀取檔案與歷史、讀 PR 與 Review、推送非 `main` 分支、開 PR、修改 PR 標題與描述 | 已核對（本 repo 實際紀錄） |
| 未嘗試的操作 | 留言、送出 Review、合併、推送 `main`（依規則不得執行）、修改設定 | — |
| 被擋的讀取 | 協作者、Pages、Actions 權限、Secrets、hooks、keys、environments（proxy 擋下）；分支保護細節（GitHub 回 integration 無權限） | 已核對 |
| 自動讀取 `AGENTS.md` | 是：repo 附加後，工作環境自動載入 `CLAUDE.md`（其中匯入 `AGENTS.md`） | 已核對（本次 session 觀察） |
| 秘密儲存方式 | 由工作環境注入的環境變數；不寫入 repo 或對話 | 已核對 |

### 2.2 Muse（MuseCode）

全部 **待回報**。請 Muse 依 §2.4 的問卷自行回報。

### 2.3 ChatGPT

全部 **待回報**。請 ChatGPT 依 §2.4 的問卷**獨立**回報其 GitHub 連接器能力（不要參考 Claude 的答案）。

已知的旁證（已核對，但只代表操作者帳號，不代表憑證身分）：PR #4、#5 的 4 份 Review 由 `ivor2662` 送出，內容 trailer 為 `Agent: chatgpt`。

### 2.4 能力回報問卷

回報方式：在本 PR 留言（ChatGPT 不推送到本分支）。**不得**貼出 Token、email、截圖、設定檔內容；只描述「能不能」與身分類型。

| # | 問題 |
| --- | --- |
| Q1 | 使用的產品與工具名稱（以及版本，若知道） |
| Q2 | 連線 GitHub 的方式：官方連接器、MCP server（哪一個）、`gh` CLI、Token、GitHub App，或其他 |
| Q3 | **憑證身分**：用哪個帳號或 App 的憑證？如何確認（例如工具顯示的登入帳號、`GET /user` 的 login）？ |
| Q4 | **Commit 作者／提交者**：若會 commit，作者名稱如何設定？ |
| Q5 | 能否做到（實測過的寫「已實測」，沒測過的寫「未測」）：讀取指定 commit 的檔案、讀 PR 與 Review、在 PR 留言、送出 Review、推送分支、開 PR。**不要實測合併、推送 `main` 或修改設定** |
| Q6 | 開始工作時是否會自動讀取 `AGENTS.md` 或其他專案指示檔 |
| Q7 | 憑證存放的類型（例如工具內建的秘密儲存、環境變數），不要寫出內容 |
| Q8 | 第 4 項測試：讀取時 `main` 的 commit SHA，以及該 commit 中 `AGENTS.md` 的 blob SHA |
| Q9 | 已知的限制或被拒絕的操作 |

## 3. 身分比對

三種身分分開記錄，不互相推定（定義見 [MILI-M1-001「身分的區分」](tasks/MILI-M1-001.md)）。

| Agent | GitHub 操作者 | Commit 作者／提交者 | 憑證身分 |
| --- | --- | --- | --- |
| Claude | `ivorchen-cyber`（PR #1、#4、#5）— 已核對 | PR #1–#4：名稱 `ivor2662`；`521160e` 起：`ivorchen-cyber (Claude)` — 已核對 | `ivorchen-cyber`，integration — 已核對（類型為推論） |
| Muse | 待回報（PR #2、#3 的開立者是 `ivor2662`，但無法確認是否為 Muse） | 待回報（PR #2、#3 的 commit 作者是 `ivor2662`，與 Claude 的舊 commit 無法區分） | 待回報 |
| ChatGPT | 待回報（Review 送出者是 `ivor2662`，內容自稱 chatgpt） | 待回報（尚未見到 ChatGPT 的 commit） | 待回報 |
| Ivor | `ivor2662`（PR #4、#5 的合併者；但同帳號也被 Agent 使用，無法單憑此確認是本人） | — | — |

### 3.1 歷史 commit 的身分紀錄（已核對，2026-12-16 17:58）

| PR | Commit 數 | 作者名稱 → GitHub 關聯帳號 | 提交者關聯帳號 | `Agent:` trailer |
| --- | --- | --- | --- | --- |
| #2 | 10 | `ivor2662` → `ivor2662` | `ivor2662` | 全部沒有 |
| #3 | 1 | `ivor2662` → `ivor2662` | `ivor2662` | 沒有 |
| #4 | 9 | `ivor2662` → `ivor2662` | `ivor2662` | 全部 `claude` |
| #5 | 4 | `ivorchen-cyber (Claude)` → `ivorchen-cyber` | `ivorchen-cyber` | 全部 `claude` |

全部 commit 皆未簽章（`verified=false`）。

**結論**：在 M0 之前（PR #2、#3）的 commit 無法分辨是哪個 Agent 寫的；PR #4 只能靠 trailer 判斷；自 PR #5 起，Claude 的 commit 作者與操作帳號一致。這些都只是追蹤資訊，不構成身分驗證。

## 4. 獨立身分方案比較

| 面向 | 機器帳號 | GitHub App（每個 Agent 一個） | 細粒度 Token（建在 `ivor2662` 上） |
| --- | --- | --- | --- |
| 身分隔離 | 有：每個帳號是獨立的使用者 | 有：動作會標示為 App 執行；可代表使用者，也可獨立運作 | **沒有**：以建立者身分運作，GitHub 上顯示為 `ivor2662` |
| 數量限制 | 條款：一人除個人帳號外，最多一個免費機器帳號 | 無帳號數量限制（每個 App 獨立建立） | 數量上限【待確認】（GitHub Enterprise Server 文件寫 50 個，github.com 未查證） |
| 權限控制 | 協作者權限等級（read／write／admin 等）；搭配該帳號自己的細粒度 Token 可再縮小 | 細粒度權限，可只給 PR 與 Issue、不給程式內容；安裝時選擇可存取的 repo | 細粒度權限、可限定 repo；但上限是建立者本身的權限 |
| 憑證有效期 | 依該帳號 Token 的設定 | 安裝存取 Token 約 1 小時到期 | 可設定到期日 |
| 管理成本 | 需維護另一組帳號（email、2FA、密碼）；擁有者對其行為負責 | 需建立 App、保管私鑰、產生短效 Token；Agent 工具必須支援 App 驗證 | 最低 |
| 費用 | 免費（限一個） | 免費 | 免費 |
| 與 Agent 工具的相容性 | 任何支援 Token 的工具都能用 | 【待確認】Muse、ChatGPT 連接器是否支援以 App 身分驗證 | 任何支援 Token 的工具都能用 |
| 對 SECURITY.md §6.3 的意義 | 只能隔離「一個」Agent 與 Ivor | 可讓每個 Agent 都與 Ivor 分開 | 無法讓 `ivor2662` 成為 Ivor 專屬 |

**初步建議**（供決策，未核可）：

1. 細粒度 Token 建在 `ivor2662` 上，只能做「最小權限」，**不能**解決身分問題，不單獨採用。
2. 優先評估 **GitHub App**：唯一能讓三個 Agent 都與 Ivor 分開、又不違反帳號數量限制的做法；先確認各 Agent 工具是否支援（§2.4 Q2–Q3 的回報）。
3. 若某個 Agent 的工具不支援 App，該 Agent 可使用唯一的免費機器帳號；其餘 Agent 仍需 App。
4. Claude 已使用 `ivorchen-cyber`，須先確認此帳號的性質與是否專屬（§1.2 的 1-g），再決定是否沿用。

## 5. 同一 commit 讀取測試

步驟：各 Agent 在**同一時段**讀取 `main`，回報 commit SHA 與該 commit 中 `AGENTS.md` 的 blob SHA；以本 PR 留言回報（§2.4 Q8）。

| Agent | 讀取時間 | `main` commit SHA | `AGENTS.md` blob SHA | 方法 | 一致？ |
| --- | --- | --- | --- | --- | --- |
| Claude | 2026-12-16 17:58 | `a8ab5b5bfa0ef44dd83c1dd80b8c8b4ba7f5f0fd` | `e18fe6cac5cf8280e0577fb2a2a37c79daa66993` | git 與 REST API 各查一次，結果相同 | 基準 |
| Muse | 待回報 | | | | |
| ChatGPT | 待回報 | | | | |

判讀：若回報時 `main` 已有新 commit，SHA 不同屬正常，需同時回報讀取時間；只要在同一 commit 下 `AGENTS.md` 的 blob SHA 相同即視為一致。

## 6. PR／Review／交接流程測試（只設計，不執行）

執行需另行核可（建議編號 `MILI-M1-002`）。

| 步驟 | 動作 | 執行者 | 檢查點 |
| --- | --- | --- | --- |
| 1 | 建立測試任務檔與分支（只新增一個說明檔，例如 `docs/agents/tasks/` 下的測試紀錄） | claude | 分支命名、trailer 正確 |
| 2 | 開 PR，附交接區塊 | claude | PR 標題含 Task ID；交接區塊完整 |
| 3 | 讀取 PR 並以 Review 回覆 | chatgpt | Review 操作者帳號、內容 trailer；三種身分分別記錄 |
| 4 | 依 Review 修改並追加交接 | claude 或 muse | append-only；新 Head SHA |
| 5 | 複驗 | chatgpt | 以新 SHA 為準 |
| 6 | 關閉 PR，不合併（或由 Ivor 本人合併） | ivor | 過渡期規則 |

成功條件：全程不需要 Ivor 轉貼內容（只需轉達 PR 網址），且每一步的三種身分都被正確記錄。

## 7. M1 決策清單（需 Ivor 決定）

| # | 事項 | 建議 | 依據 |
| --- | --- | --- | --- |
| D1 | `gh-pages` 公開網站是否保留 | 先確認網址是否可公開開啟與內容（1-d）；若非經授權的發布，由 Ivor 本人決定關閉或保留 | §0 發現 2 |
| D2 | `main` 是否設定保護 | 建議由 Ivor 本人建立一個 Ruleset：禁止刪除與 force push、必須經 PR。是否要求核可數，需配合 D3（若 Agent 與 Ivor 共用帳號，作者無法核可自己的 PR） | §0 發現 1、8 |
| D3 | 各 Agent 的獨立身分做法 | 優先 GitHub App；不支援者用唯一的機器帳號；不採用在 `ivor2662` 上建 Token 作為隔離手段 | §4 |
| D4 | `ivorchen-cyber` 的定位 | 確認擁有者與使用者；若僅供 Claude 使用，可在 D3 中保留為 Claude 的身分 | §1.2 的 1-g |
| D5 | 帳號名稱是否改用代稱 | 維持 login（已公開於 repo），或改代稱；選定後套用到所有 `docs/agents/` 文件 | MILI-M1-001 待確認 4 |
| D6 | 是否核可 `MILI-M1-002`（§6 的流程測試） | 在 D3 至少完成一個 Agent 的獨立身分後再做，測試才有意義 | §6 |

## 8. 本報告的資料處理自我檢查

- 不含 email、Token、截圖、帳號數字 ID、installation ID。
- GitHub login 只有 `ivor2662`、`ivorchen-cyber`，皆已公開出現在本 repo 的 PR 或 commit 紀錄。
- 未進行任何建立或變更操作；所有 API 呼叫皆為 GET。

## 9. 參考資料（官方文件，2026-12-16 查詢）

- GitHub Terms of Service（帳號規定、機器帳號）：https://docs.github.com/en/site-policy/github-terms/github-terms-of-service
- Deciding when to build a GitHub App：https://docs.github.com/en/apps/creating-github-apps/about-creating-github-apps/deciding-when-to-build-a-github-app
- About GitHub Apps and OAuth apps：https://docs.github.com/en/apps/oauth-apps/building-oauth-apps/differences-between-github-apps-and-oauth-apps
- Managing your personal access tokens：https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens
- About rulesets：https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets
