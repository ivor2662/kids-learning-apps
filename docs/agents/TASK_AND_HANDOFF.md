# Task ID 與 Agent 交接規格

## 1. Task ID

```
MILI-<軌道>-<三位數流水號>
```

| 軌道 | 意義 | 範例 |
| --- | --- | --- |
| `S0`–`S7` | 路線圖的階段 0–7（[V2_ROADMAP.md §2](../V2_ROADMAP.md)） | `MILI-S2-004` |
| `M0`–`M3` | 多 Agent 基礎建設里程碑（[INTEGRATION_ROADMAP.md](INTEGRATION_ROADMAP.md)） | `MILI-M0-001` |
| `OPS` | 發布、部署、實機測試、帳號與設定等營運工作 | `MILI-OPS-002` |

- 正規表示式：`^MILI-(S[0-7]|M[0-3]|OPS)-[0-9]{3}$`
- 流水號在每個軌道內遞增，**永不重用**；任務取消也保留編號。
- 軌道不用 `P0`／`P1`／`P2`，那是功能優先級。任務的功能優先級寫在任務檔的 `priority` 欄位。
- 由 Claude 配發 Task ID 並建立任務檔；Ivor 也可以直接指定。

### 1.1 與 Git 的對應

| 物件 | 規則 | 範例 |
| --- | --- | --- |
| 分支 | `<類型>/<Task ID>-<簡短英文>` | `feat/MILI-S2-004-choice-engine` |
| Commit trailer | `Task: <ID>`、`Agent: <claude|muse|chatgpt|ivor>` | 見 AGENTS.md §4 |
| PR 標題 | `[<Task ID>] <中文標題>` | `[MILI-S2-004] P0 單選題作答引擎` |
| 一個 PR 對應 | 一個任務（大任務可拆子任務，各自有 ID） | — |

所有 Agent 目前可能都以 Ivor 的 GitHub 帳號 commit，`Agent:` trailer 是唯一能分辨作者的方式，不能省略。**trailer 只用於追蹤，不是身分驗證**：任何人都能寫任何 trailer，核可的判斷依 [SECURITY.md §6](SECURITY.md)。

## 2. 任務檔

位置：`docs/agents/tasks/<Task ID>.md`。任務檔隨著該任務的分支一起合併。

### 2.1 狀態

```
draft → ready → in_progress → in_review ⇄ changes_requested → approved → merged → done
                    │                                                         
                    └──→ blocked（等待決定或外部條件）     任何狀態 ──→ cancelled
```

| 狀態 | 進入條件 | 由誰改 |
| --- | --- | --- |
| `draft` | Claude 建立任務檔 | Claude |
| `ready` | Ivor 核可開工 | Claude 依 Ivor 的核可更新，並在任務檔寫明核可證據（SECURITY.md §6.1 的管道與連結或日期） |
| `in_progress` | 負責人開始工作 | 負責人 |
| `in_review` | PR 已開、交接給審查者 | 負責人 |
| `changes_requested` | 審查者要求修改 | 審查者（在 PR）；負責人同步到任務檔 |
| `approved` | 審查通過、Ivor 決定合併 | 過渡期內（SECURITY.md §6.2）由 Ivor 本人合併，狀態可直接記為 `merged` |
| `merged` | PR 已合併 | 任一 Agent 依 GitHub 合併紀錄更新，附合併 commit SHA |
| `done` | 合併後的驗收（含實機，若需要）完成 | Ivor 確認 |
| `blocked` | 等待決定、裝置、外部條件 | 任何 Agent，須寫明原因與等誰 |
| `cancelled` | Ivor 取消 | 依 Ivor 決定更新 |

### 2.2 任務檔範本

````markdown
# <Task ID> <標題>

| 欄位 | 內容 |
| --- | --- |
| 狀態 | draft |
| 軌道／階段 | S2 |
| 功能優先級 | P0（引用 V2_PRODUCT_SPEC.md §4 的編號，例如 F-C-04） |
| 負責人 | muse |
| 審查者 | chatgpt（架構符合性：claude） |
| 核可人 | ivor |
| 分支 | feat/MILI-S2-004-choice-engine |
| PR | （開 PR 後填入） |
| 相關規格 | V2_ARCHITECTURE.md §4.2–4.3；V2_QUESTION_SCHEMA.md §5.1 |
| 依賴 | MILI-S2-003 |

## 目標
一兩句話。

## 範圍
- 要做：…
- 不做：…

## 驗收標準
- [ ] 可驗證的條件 1（指令、預期結果）
- [ ] 可驗證的條件 2

## 限制
- 例：不修改 apps/、scripts/；不發布。

## 待確認
- 【待確認】…

## 交接紀錄
（只增不改，最新的放最下面）
````

## 3. 交接（Handoff）

每次工作換手（Claude → Muse、Muse → ChatGPT、ChatGPT → Muse、任何人 → Ivor）都要寫一筆交接紀錄：

- **寫在任務檔的「交接紀錄」段落**（永久保存）。
- **同時貼在 PR 留言或 PR 描述**（讓收件者在 GitHub 看得到）。

### 3.1 交接區塊格式

```markdown
### <YYYY-MM-DD HH:MM> <from> → <to>｜<狀態轉換>

- Task：MILI-S2-004
- 分支／Commit：feat/MILI-S2-004-choice-engine @ 1a2b3c4
- PR：https://github.com/ivor2662/kids-learning-apps/pull/N
- 完成：
  - …
- 驗證：
  - `npm test`：32/32 通過（Node 22）
  - 實機：未測／已測（日期、裝置、版本）
- 未完成／已知問題：
  - …
- 需要決定：
  - 【待確認】…（決定者：ivor）
- 請下一位：
  - 具體要做的事，一到三項
- 不要做：
  - 這次交接特別要避免的事（可省略）
```

欄位規則：

| 欄位 | 規則 |
| --- | --- |
| 時間 | 台灣時間（UTC+8） |
| from／to | `claude`、`muse`、`chatgpt`、`ivor` |
| 狀態轉換 | 例：`in_progress → in_review` |
| 分支／Commit | 必填，SHA 至少 7 碼；文件類交接也要寫 |
| 驗證 | 寫實際跑過的指令與結果；沒跑就寫「未執行」並說明原因 |
| 需要決定 | 沒有就寫「無」 |
| 請下一位 | 必填，讓收件者不必讀完整段對話就能開始 |

### 3.2 審查結果格式（ChatGPT → 作者）

```markdown
### <YYYY-MM-DD HH:MM> chatgpt → <作者>｜審查結果：REQUEST_CHANGES

- 審查範圍：PR #N @ <SHA>，對照 <任務檔、規格章節>
- 阻擋：
  1. <檔案:行號> 問題、為何違反哪條規格、建議修法
- 重要：
  1. …
- 建議：
  1. …
- 已確認沒問題的部分：…
- 結論：APPROVE／REQUEST_CHANGES／COMMENT
```

審查以 commit SHA 為準；作者推了新 commit，審查者要針對新 SHA 重新確認。

## 4. 不是交接的東西

- 對話紀錄本身不算交接；交接的重點必須寫進上述區塊。
- 「請看上面的討論」不是有效的「請下一位」。
- Agent 之間的即時訊息（未來的 OpenAB）只能附上 Task ID、PR、SHA 作為指標，內容仍以 repo 中的交接區塊為準。
