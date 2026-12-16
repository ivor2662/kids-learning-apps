# 多 Agent 工作流程

## 1. 標準流程

```mermaid
flowchart TD
    A[Ivor 提出需求] --> B[Claude 建立任務檔 draft<br/>目標、範圍、驗收標準、相關規格]
    B --> C{Ivor 核可開工?}
    C -->|否或要修改| B
    C -->|未回覆| W1[[等待 Ivor：維持 draft，不開工]]
    C -->|是 → ready| D{需要改規格?}
    D -->|是| E[Claude 開文件 PR] --> F[ChatGPT 審查] --> G{Ivor 本人合併文件 PR?}
    G -->|否| E
    G -->|是| H
    D -->|否| H[Muse 實作與自動化測試<br/>in_progress]
    H --> I[Muse 開 PR＋交接區塊<br/>in_review]
    I --> J[ChatGPT 獨立審查]
    I -.碰到架構時.-> K[Claude 架構符合性檢查]
    J --> L{審查與架構檢查<br/>都已完成?}
    K --> L
    L -->|尚未完成| W2[[等待審查：維持 in_review<br/>作者不得自行推進]]
    L -->|有阻擋問題| X[changes_requested] --> H
    L -->|都通過| M{需要實機驗收?}
    M -->|是| N[Ivor 在 iPad 驗收<br/>Muse 準備步驟]
    N -->|不通過| X
    N -->|未進行| W3[[等待 Ivor 實機驗收]]
    N -->|通過| O
    M -->|否| O{Ivor 決定合併?}
    O -->|否：需修改| X
    O -->|否：不做了| Z[cancelled]
    O -->|暫緩| W4[[blocked：等待 Ivor 決定]]
    O -->|是| P[Ivor 本人合併 → merged]
    P --> Q{需要發布?}
    Q -->|否| T[done]
    Q -->|是| R[Ivor 本人發布<br/>或在對話中直接要求 Claude 發布 artifact] --> T
    X -.同一 PR 修改超過 3 輪.-> E2[[escalated：交 Claude 判斷規格<br/>Ivor 裁決]]
```

雙框（`[[ ]]`）是**停止點**：到了這裡，負責的 Agent 只回報狀態、不做下一步，直到停止點的條件解除。

## 2. 各步驟的輸入與輸出

| 步驟 | 負責 | 輸入 | 輸出（寫在 repo） |
| --- | --- | --- | --- |
| 需求 | Ivor | — | 對話或 Issue |
| 任務規劃 | Claude | 需求、正式文件 | 任務檔（`draft`），含驗收標準 |
| 開工核可 | Ivor | 任務檔 | 任務檔狀態 `ready`（附核可來源） |
| 規格修訂（必要時） | Claude | 任務檔 | 文件 PR，經審查與核可合併 |
| 實作 | Muse | 任務檔、正式文件 | 分支、commit、測試結果 |
| 提交審查 | Muse | 實作結果 | PR＋交接區塊；任務檔 `in_review` |
| 獨立審查 | ChatGPT | PR @ SHA、任務檔、規格 | 審查結果區塊（APPROVE／REQUEST_CHANGES） |
| 架構符合性 | Claude | 碰到架構的 PR | PR 留言：符合／不符合哪條決策 |
| 實機驗收 | Ivor | Muse 準備的步驟 | 驗證報告或任務檔中的結果 |
| 合併 | Ivor 本人（過渡期內，SECURITY.md §6.2） | 審查通過的 PR | 合併 commit；任務檔 `merged` |
| 發布 | Ivor 本人；Claude artifact 由 Claude 依 Ivor 當下的直接要求執行 | 已合併的版本 | 發布紀錄（版本、網址、時間、核可管道） |

## 3. 規則

1. **一個任務一個 PR**；大任務先拆成子任務。
2. **修改循環上限**：同一個 PR 來回修改 3 輪仍未通過，交給 Claude 判斷是否是規格問題，再由 Ivor 決定。
3. **規格問題回到 Claude**：Muse 或 ChatGPT 發現規格矛盾、缺漏時，不自行解讀；在任務檔記錄並交給 Claude。
4. **分歧裁決**：ChatGPT 與 Muse 意見不同時，Claude 提出架構觀點，Ivor 裁決，結果寫進任務檔。
5. **範圍變更只有 Ivor 能決定**：任何 Agent 都不能自行把功能移到別的優先級。
6. **同時進行的工作**：每個 Agent 同時最多 2 個開啟中的 PR；堆疊式 PR 要寫明基底。
7. **實機驗收不能省**：涉及 Apple Pencil、語音、離線、儲存、安裝方式的任務，需要 Ivor 的實機結果才能進入 `done`。
8. **等待與升級的邊界**：

   | 狀況 | 任務狀態 | 誰可以解除 | 期間不能做 |
   | --- | --- | --- | --- |
   | Ivor 尚未核可開工 | `draft` | Ivor | 開分支、寫程式 |
   | 審查或架構檢查尚未完成 | `in_review` | 審查者、Claude | 作者自行宣告通過、開下一個依賴它的任務 |
   | 等待實機驗收 | `in_review` | Ivor | 標記 `done` |
   | 等待 Ivor 的決定（範圍、取捨、合併） | `blocked`（寫明等什麼、等誰） | Ivor | 以預設值繼續 |
   | 修改超過 3 輪、或 Agent 之間無法收斂 | `blocked`，任務檔標「escalated」 | Claude 提出判斷、Ivor 裁決 | 繼續來回修改 |
   | 無法驗證核可（SECURITY.md §6.1） | 維持原狀態 | Ivor 本人 | 任何敏感動作 |

9. **建立直接連線之前的傳遞方式**（M1、M2 完成前）：Agent 之間沒有直接連線，交接由 Ivor 轉達：把 PR 網址或任務檔路徑交給下一位 Agent，下一位從 repo 讀取，不依賴 Ivor 轉述內容。

## 4. 以本任務為例（M0）

| 步驟 | 實際情況 |
| --- | --- |
| 需求 | Ivor 要求建立 Shared Memory Foundation |
| 任務規劃 | Claude 建立 `MILI-M0-001`（由 Ivor 直接指定範圍與分支名稱） |
| 實作 | 本任務只有文件，由 Claude 撰寫 |
| 審查 | ChatGPT 獨立審查本 PR，並執行 [ACCEPTANCE_M0.md](ACCEPTANCE_M0.md) 的人工項目 |
| 核可 | Ivor 本人合併；之前不進入 M1、M2 |
