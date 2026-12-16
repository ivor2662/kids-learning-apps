# docs/agents — 多 Agent 共享記憶（Shared Memory）

本資料夾是所有 Agent 共用的工作記憶。規則入口是根目錄的 [AGENTS.md](../../AGENTS.md)；產品與架構的正式規格在 `docs/V2_*.md`，本資料夾**只引用、不重複**。

| 檔案 | 用途 | 更新頻率 | 主要維護者 |
| --- | --- | --- | --- |
| [STATUS.md](STATUS.md) | 目前狀態快照：基準、開啟中的 PR、待決事項、已知事實 | 每次合併或狀態改變 | Claude |
| [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md) | 專案背景、正式文件索引、提案與歷史文件清單 | 文件新增或狀態改變時 | Claude |
| [ROLES.md](ROLES.md) | 角色、責任邊界、權限矩陣 | 角色調整時 | Claude（Ivor 核可） |
| [SOURCE_OF_TRUTH.md](SOURCE_OF_TRUTH.md) | GitHub 作為唯一事實來源的規則與優先順序 | 很少 | Claude |
| [TASK_AND_HANDOFF.md](TASK_AND_HANDOFF.md) | Task ID、任務檔、交接格式與範本 | 很少 | Claude |
| [SECURITY.md](SECURITY.md) | Agent 資安與權限限制 | 很少 | Claude（Ivor 核可） |
| [WORKFLOW.md](WORKFLOW.md) | 多 Agent 工作流程與狀態機 | 很少 | Claude |
| [INTEGRATION_ROADMAP.md](INTEGRATION_ROADMAP.md) | GitHub MCP、OpenAB、Orchestrator 的整合規劃（M1–M3） | 每個里程碑 | Claude |
| [ACCEPTANCE_M0.md](ACCEPTANCE_M0.md) | Shared Memory 驗收測試規格與 M0 結果 | 驗收時 | Claude 撰寫，審查者執行人工項 |
| [tasks/](tasks/) | 每個任務一個檔案：目標、範圍、驗收標準、交接紀錄 | 每次交接 | 任務負責人 |

## 寫入原則

1. **只寫事實與決定，並附來源**：PR 編號、commit SHA、文件章節。
2. **不複製正式規格**：需要時用連結指到 `docs/V2_*.md` 的章節。
3. **狀態類資訊集中在 STATUS.md**，其他檔案只放規則。
4. **交接紀錄只增不改**；寫錯時新增一筆更正，不刪舊紀錄。
5. **公開 repo**：遵守 [SECURITY.md](SECURITY.md)，不寫任何秘密或個人資料。
