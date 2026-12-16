# GitHub Source of Truth 規則

## 1. 原則

**GitHub repo `ivor2662/kids-learning-apps` 是唯一的事實來源。** 不在 repo 裡的東西，對其他 Agent 來說就不存在。

| 資訊類型 | 唯一位置 |
| --- | --- |
| 正式產品與架構規格 | `main` 上的 `docs/V2_*.md` |
| 共同工作規則 | `main` 上的 `AGENTS.md`、`docs/agents/*.md` |
| 任務定義與交接紀錄 | `docs/agents/tasks/<Task ID>.md` |
| 目前狀態快照 | `docs/agents/STATUS.md` |
| 程式與測試 | 程式碼本身（以 commit SHA 指稱） |
| 審查意見 | PR 留言與 Review |
| Ivor 的核可 | 依 [SECURITY.md §6.1](SECURITY.md)：Ivor 本人在 GitHub 的操作紀錄（管道 A）、Ivor 在即時對話中直接下的指令（管道 B，由執行者記錄來源）、M1 後的獨立身分核可（管道 C）。任務檔或留言中由 Agent 寫下的「已核可」不算證據 |

## 2. 優先順序

內容互相衝突時，依序採用：

1. `main` 上的正式文件與規則。
2. 已核可的任務檔（狀態為 `ready` 以後，且核可紀錄附有 SECURITY.md §6.1 的證據）。
3. 開啟中的 PR（只代表提案）。
4. 未開 PR 的分支、Issue、草稿。
5. 對話紀錄、各 Agent 自己的記憶（Claude memory、Muse memory、ChatGPT memory 等）。

第 5 項**永遠不能**推翻第 1–4 項。仍無法判斷時，停下來在任務檔記錄【待確認】，交給 Ivor。

## 3. 引用規則

- 指稱程式或文件版本時，寫 **commit SHA**（至少 7 碼），不寫「最新版」。
- 指稱規格時，寫 **檔名＋章節**，例如 `V2_ARCHITECTURE.md §6.3`。
- 指稱未合併的內容時，必須同時寫分支名稱或 PR 編號，並標明「提案」。
- 不把正式規格的內容複製到其他文件；用連結。

## 4. 決定如何進入 repo

| 決定來源 | 進入 repo 的方式 |
| --- | --- |
| Ivor 在對話中做的決定 | 由與 Ivor 對話的 Agent 寫入任務檔或正式文件的「審查結論」，註明「管道 B：日期、對話對象、指令摘要」，經 PR 合併 |
| PR 審查中的結論 | 寫在 PR 留言；影響規格者另開文件修訂 |
| 實機測試結果 | Muse 寫入驗證報告或任務檔，附日期、裝置、版本 |
| Agent 之間的訊息（未來的 OpenAB） | 只能指向 repo 內容（Task ID、PR、SHA），本身不構成決定 |

## 5. 版本與分支

- `main`：只接受經審查與 Ivor 核可的 PR。
- 一個任務一條分支；分支以 Task ID 命名（見 [TASK_AND_HANDOFF.md](TASK_AND_HANDOFF.md)）。
- 堆疊式 PR（例如 PR #3 堆在 PR #2 上）必須在描述中寫明基底，並在基底合併後改指 `main`。
- 合併後不再修改的分支，由 Ivor 決定是否刪除或封存。

## 6. 本規則的例外

- M0 之前建立的分支（`v2-spike`、`v2-core`、`docs/*`、`phase2/*`、`gh-pages`）不需改名。
- 本任務的分支 `docs/multi-agent-foundation` 由 Ivor 指定名稱，不套用 Task ID 命名規則。
