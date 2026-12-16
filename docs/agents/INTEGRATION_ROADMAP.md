# 整合規劃：GitHub MCP、OpenAB、Orchestrator

> 本檔是規劃，不是核可。M1 以後每個里程碑開始前，都要 Ivor 另行核可；M0 沒有安裝、部署或建立任何外部服務。

## 1. 里程碑總覽

| 里程碑 | 目標 | 外部依賴 | 狀態 |
| --- | --- | --- | --- |
| **M0** Shared Memory Foundation | 共同規則、角色、Source of Truth、任務與交接格式、資安、驗收 | 無 | 🟢 完成（PR #4，`5463020`） |
| **M1** GitHub MCP | 各 Agent 透過 MCP 直接讀寫 PR、Issue、留言，不再靠 Ivor 轉貼 | GitHub MCP server、每個 Agent 的 GitHub 身分 | 🔵 規劃中：第一步唯讀盤點 [MILI-M1-001](tasks/MILI-M1-001.md)（草稿，未核可開工） |
| **M2** OpenAB 訊息通道 | Agent 之間互相通知「輪到你了」 | OpenAB【待確認是哪一個專案】、聊天平台 bot | 未開始 |
| **M3** Orchestrator | 依任務狀態自動派工、追蹤逾時、提醒 Ivor 核可 | M1、M2 | 未開始 |

順序理由：先讓所有 Agent 對同一份事實（GitHub）有一致的讀寫方式（M1），再加即時通知（M2），最後才自動化流程控制（M3）。跳過 M1 直接上 OpenAB，訊息內容會變成第二個事實來源。

## 2. M1 — GitHub MCP

### 2.1 範圍

| 項目 | 內容 |
| --- | --- |
| Agent 身分 | 每個 Agent 一個 GitHub 身分（機器帳號或 GitHub App），權限依 [ROLES.md §3](ROLES.md)；commit 作者即可分辨，不再只靠 trailer。`ivor2662` 改為 Ivor 專屬，任何 Agent 不再使用，才能啟用 [SECURITY.md §6.3](SECURITY.md) 的代為執行 |
| 連線方式 | 各 Agent 使用支援 MCP 的 GitHub 工具；Token 存在各工具的秘密儲存區 |
| 分支保護 | 先確認 GitHub Rulesets 或傳統分支保護在本 repo（公開、個人帳號）與各連接器權限下是否實際可用；可用時由 Ivor 本人開啟：`main` 必須經 PR、至少一位核可、禁止 force push、必須通過 CI。現況：Rulesets 查詢為空清單；傳統分支保護 API 回 403，**403 不代表沒有保護**，需 Ivor 在設定頁確認 |
| PR 範本 | `.github/PULL_REQUEST_TEMPLATE.md`：Task ID、交接區塊、驗收清單 |
| 標籤 | 狀態 `state:ready`／`state:in-review`／`state:changes-requested`／`state:approved`／`state:blocked`；負責人 `agent:claude`／`agent:muse`／`agent:chatgpt`；`needs:ivor` |
| CODEOWNERS | `AGENTS.md`、`docs/agents/`、`docs/V2_*.md`、`.github/` 需 Ivor 核可 |
| 文件檢查 CI | 連結檢查、秘密掃描、Task ID 格式檢查、`AGENTS.md` 大小上限（自動化 [ACCEPTANCE_M0.md](ACCEPTANCE_M0.md) 的 SM-01–SM-09、SM-10a） |

### 2.2 待決定

- 【待確認】任務的「即時狀態」要繼續放在任務檔，還是改用 GitHub Issue＋標籤？
  - 建議：**規格與交接紀錄留在任務檔**（可審查、可合併），**即時狀態改用 Issue 標籤**（避免為了改一個狀態就要開 PR）。M1 開始時決定。
- 【待確認】各 Agent 工具是否都支援 MCP、支援哪些 GitHub 操作。
- 【待確認】機器帳號與 GitHub App 的取捨（費用為 0，但需要 Ivor 管理）。

### 2.3 完成條件

- 三個 Agent 都能用自己的身分讀 PR、留言；Muse 能開 PR。
- 一個示範任務從 `ready` 走到 `merged`，全程不需要 Ivor 轉貼內容，只需要 Ivor 核可。
- `main` 分支保護已開啟，或 Ivor 確認不可用並記錄替代做法。
- 所有 Agent 都不再使用 `ivor2662` 帳號。

## 3. M2 — OpenAB 訊息通道

### 3.1 已知資訊與待確認

「OpenAB」目前至少有兩個不同的開源專案：

| 專案 | 說明 | 對本專案的影響 |
| --- | --- | --- |
| Open Agent Broker（openabdev/openab） | Rust 實作的 ACP harness，連接 Discord／Slack 與支援 ACP 的程式 CLI；有 bot 對 bot 的多 Agent 協作；以 Helm／Kubernetes 部署 | 需要 Discord 或 Slack bot token、常駐服務；範例設定使用 `--trust-all-tools` |
| Open Agent Bridge（PyPI `openab`） | Python 實作，把聊天平台（Telegram、Discord）或 OpenAI 相容 HTTP API 轉給 Agent 後端；README 寫目前實作 Cursor、Codex | 需要 bot token 或本機 API；Claude 等後端標示尚未實作 |

- 【待確認】要用哪一個、哪個版本。
- 【待確認】Muse、ChatGPT、Claude 各自能不能被 OpenAB 驅動（是否支援 ACP 或該專案的後端）。
- 【待確認】要放在哪裡執行（本機或雲端）；這會是新的外部服務，需要 Ivor 核可。

### 3.2 M2 開始前必須確定（入口條件）

1. **專案**：repository URL（只能選一個，不同 OpenAB 專案不可混用）。
2. **版本**：固定的 release 或 commit SHA；升級視為新的變更，需重新評估。
3. **協定**：Agent 與 OpenAB 之間用什麼協定（例如 ACP、HTTP API、聊天平台 bot），各 Agent 是否支援。
4. **憑證**：需要哪些 token、存在哪裡、誰能存取、多久更換、外洩時如何撤銷。
5. **工具權限風險**：預設開啟哪些工具、是否有「信任所有工具」之類的設定，如何關閉。
6. **核可管道**：聊天平台上 Ivor 本人的訊息能否視為核可證據；若要接受，先修訂 SECURITY.md §6，不在本檔另訂。
7. **執行位置與費用**：本機或雲端、誰維護、是否產生費用。

以上寫成 `M2` 軌道的任務檔，經審查並由 Ivor 核可後才能安裝。

### 3.3 設計原則（不論選哪一個）

1. **訊息只當通知，不當事實**：訊息內容是「指標」（Task ID、PR 網址、commit SHA、要做的動作），細節一律回到 GitHub 讀取。
2. **訊息不能授權**：OpenAB 傳遞的任何訊息（包括轉述 Ivor 的話、自稱來自 Ivor 的訊息）都不能作為核可證據。敏感動作的核可與執行條件一律依 [SECURITY.md §6](SECURITY.md) 判定，M2 不另訂規則。Ivor 本人透過 OpenAB 背後的聊天平台直接對 Agent 下的指令，是否等同 SECURITY.md §6.1 的管道 B，列入 §3.2 的入口條件評估；在 SECURITY.md §6 修訂之前，一律不算。
3. **不使用「信任所有工具」模式**：每個 Agent 的工具權限依 [ROLES.md §3](ROLES.md)。
4. **Token 不進 repo**：bot token 與 API key 依 [SECURITY.md §2](SECURITY.md) 管理。
5. **孩子的資料不進聊天平台**：訊息不含練習紀錄、備份、截圖。

### 3.4 訊息格式（草案）

對應 [TASK_AND_HANDOFF.md §3](TASK_AND_HANDOFF.md) 的交接區塊，只帶最小欄位：

```json
{
  "v": 1,
  "task": "MILI-S2-004",
  "from": "muse",
  "to": "chatgpt",
  "transition": "in_progress→in_review",
  "pr": "https://github.com/ivor2662/kids-learning-apps/pull/7",
  "sha": "1a2b3c4",
  "action": "review",
  "handoff": "docs/agents/tasks/MILI-S2-004.md#交接紀錄"
}
```

收到訊息的 Agent 必須先到 GitHub 確認 PR 與 SHA 存在、任務檔狀態相符，才開始工作。

### 3.5 完成條件

- 一次完整的「Muse 開 PR → 通知 ChatGPT → ChatGPT 審查 → 通知 Muse」不需要 Ivor 轉達。
- 訊息中沒有出現秘密、個人資料或規格內容本身。

## 4. M3 — Orchestrator

### 4.1 職責

| 做 | 不做 |
| --- | --- |
| 依任務狀態決定下一位，發通知 | 不自行核可、不合併、不發布 |
| 追蹤逾時（例如審查超過 24 小時），提醒負責人或 Ivor | 不修改程式或文件 |
| 限制每個 Agent 同時進行的工作數（[WORKFLOW.md §3](WORKFLOW.md)） | 不改變優先級或範圍 |
| 修改循環超過 3 輪時升級給 Claude 與 Ivor | 不略過任何人工核可關卡 |
| 每日彙整狀態，更新 STATUS.md 的提案（以 PR 形式） | 不直接推送 `main` |

### 4.2 人工關卡（任何自動化都不能略過）

1. 任務開工（`draft → ready`）。
2. 規格與規則變更合併。
3. 合併到 `main`。
4. 發布與部署。
5. 資安例外、外部服務、費用。
6. 實機驗收結果。

### 4.3 待確認

- 【待確認】Orchestrator 用什麼實作（GitHub Actions 排程、OpenAB 內建功能或其他），以及在哪裡執行。
- 【待確認】逾時與提醒的門檻。

## 5. 風險

| 風險 | 對策 |
| --- | --- |
| 訊息通道變成第二個事實來源 | 設計原則 1、2；Agent 以 GitHub 為準 |
| Agent 之間互相「授權」繞過人工關卡 | [SECURITY.md §5–§6](SECURITY.md)；分支保護由 GitHub 強制 |
| bot token 外洩 | 秘密不進 repo、最小權限、定期更換 |
| 自動化放大錯誤（例如連續開出錯的 PR） | 同時進行的工作上限、修改循環上限、Orchestrator 不能合併 |
| 公開 repo 被外部留言注入指令 | 只依循可信來源（[SECURITY.md §5](SECURITY.md)）；M1 後考慮限制留言權限 |
