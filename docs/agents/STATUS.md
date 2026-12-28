# 目前狀態快照

| 項目 | 內容 |
| --- | --- |
| 更新時間 | 2026-12-16 17:10（UTC+8） |
| 更新者 | claude（`MILI-M0-002`） |
| 正式基準 | `main` @ `5463020`：V2 設計文件 v0.3.1（最後修改於 `d31ca10`）；多 Agent 規則（`AGENTS.md`、`docs/agents/`）自 `5463020` 起生效 |

> 本檔只放狀態，不放規則，而且**只是快照**。每次開始工作都要到 GitHub 查即時狀態（PR 是否開啟、Head SHA、最新 Review 與留言）；與本檔不同時以 GitHub 為準，並在工作回報中註明差異。
>
> **部分更新**（2026-12-28 22:47，claude，`MILI-S3-010`，`main` @ `029a9e6`）：只更新 §1 的階段 3 與 §6 題庫。其他內容仍是上表時間的快照，等 PR #6 合併時更新。

## 1. 路線圖階段

依 `main` 上的 [V2_ROADMAP.md §6](../V2_ROADMAP.md)：階段 0 已完成。階段 1 與階段 2 的實際進度在開啟中的 PR，尚未合併：

| 階段 | 進度 | 位置 |
| --- | --- | --- |
| 0 架構與規格設計 | 🟢 已合併 | PR #1 |
| 1 技術驗證 | 🟡 驗證程式與報告在審查中；iPad 實機項目部分完成 | PR #2（`v2-spike` @ `279388e`） |
| 2 骨架與 P0 引擎 | 🟡 核心邏輯在審查中 | PR #3（`v2-core` @ `2454413`，基底為 `v2-spike`） |
| 3 P0 教材與第一個可用版本 | 🟡 部分教材已合併（見 §6）；App 未開始 | PR #7–#15 |
| 4–7 | 🔵 未開始 | — |

## 2. 開啟中的 PR

| PR | 分支 | 內容 | 等待 |
| --- | --- | --- | --- |
| [#2](https://github.com/ivor2662/kids-learning-apps/pull/2) | `v2-spike` → `main` | 階段 1 驗證程式；設計文件 v0.4 草案（獨立 PWA）；CI workflow | 獨立審查、iPad 驗收、Ivor 核可 |
| [#3](https://github.com/ivor2662/kids-learning-apps/pull/3) | `v2-core` → `v2-spike` | 階段 2 作答引擎、進度、JSON 備份核心 | PR #2 合併後改指 `main`，再審查 |
| [#5](https://github.com/ivor2662/kids-learning-apps/pull/5) | `docs/MILI-M0-002-closeout-m1-draft` → `main` | M0 收尾、M1 第一步任務草稿 | ChatGPT 審查、Ivor 本人合併 |

## 3. 已知事實（影響後續決定）

| 事實 | 來源 | 狀態 |
| --- | --- | --- |
| Claude artifact 頁面在孩子的 iPad（iPadOS 18.7.8）顯示需要 iPadOS 26.2，Claude App 與 Safari 都打不開 | [ENV_FINDINGS.md](https://github.com/ivor2662/kids-learning-apps/blob/docs/arch-change-proposal/docs/ENV_FINDINGS.md)（分支 `docs/arch-change-proposal`，未合併） | 實機觀察；與 `main` 上 v0.3.1「發布到 Claude artifact」的前提衝突 |
| PR #2 提議改為獨立 PWA（同源靜態檔、主畫面安裝、離線快取） | PR #2 | 提案 |
| `gh-pages` 分支已有 V2 驗證頁的推送紀錄（2026-12-16） | `gh-pages` @ `6dbdc0c` | 【待確認】Pages 是否啟用、是否為已授權的發布 |
| 先前由 Claude 發布的 V2 驗證頁（artifact）已停止使用 | `v2-spike` 上的 V2_HANDOFF.md | — |
| 各 Agent 目前可能共用 `ivor2662` 帳號：PR #4 的 ChatGPT Review 由 `ivor2662` 送出 | PR #4 Review 6367523733 | 因此 GitHub 帳號不能證明是 Ivor 本人，核可規則見 [SECURITY.md §6](SECURITY.md) |
| `main` 沒有 Ruleset 規則；傳統分支保護 API 回 403，有無設定未確認 | GitHub API（2026-12-16 17:00 查詢） | 需 Ivor 在設定頁確認 |

## 4. 待 Ivor 決定

| # | 事項 | 相關 |
| --- | --- | --- |
| 1 | 交付方式：維持 Claude artifact（需更新 iPad 系統）或改為獨立 PWA（PR #2）或其他方案 | ARCH_CHANGE_PROPOSAL、PR #2 |
| 2 | 手動備份是否從 P1 提前到 P0（PR #2 的提案；已核可的 v0.3.1 為 P1） | V2_PRODUCT_SPEC §4 |
| 3 | `gh-pages` 發布是否已授權、是否保留公開 | §3 |
| 4 | V1 時期分支（`docs/phase1-review`、`docs/phase2-plan`、`phase2/2-0`、`docs/arch-change-proposal`）是否封存 | [PROJECT_CONTEXT.md §4](PROJECT_CONTEXT.md) |
| 5 | M0 留下的待確認事項（帳號、Muse 工具、OpenAB、CLAUDE.md 等） | [tasks/MILI-M0-001.md](tasks/MILI-M0-001.md) 待確認 1–7；部分併入 [MILI-M1-001](tasks/MILI-M1-001.md) |
| 6 | 是否核可 `MILI-M1-001` 開工 | [tasks/MILI-M1-001.md](tasks/MILI-M1-001.md) |

## 5. 進行中的任務

| Task ID | 標題 | 負責 | 狀態 |
| --- | --- | --- | --- |
| [MILI-M0-002](tasks/MILI-M0-002.md) | M0 收尾與 M1 第一步任務草稿 | claude | `in_review` |
| [MILI-M1-001](tasks/MILI-M1-001.md) | M1 唯讀環境盤點與可行性確認 | claude（規劃）、ivor、muse | `draft`（未核可開工） |

已完成：[MILI-M0-001](tasks/MILI-M0-001.md) Shared Memory Foundation（PR #4 合併，`5463020`）。

M0 之前的工作（PR #2、#3）沒有 Task ID；補編號與否由 Ivor 決定，不影響其審查。

## 6. V2 題庫

位置：`v2/content/115-1/`（115 學年度上學期）。共 29 個單元檔、1241 個 ID、79 張 SVG（`main` @ `029a9e6`）。

| Task ID | 範圍 | 內容 | PR／merge commit | 狀態 |
| --- | --- | --- | --- | --- |
| [MILI-S3-001](tasks/MILI-S3-001.md) | 三上社會（康軒）第三、四單元 | 閃卡 27、測驗 50 | #7 `b997173` | `merged` |
| [MILI-S3-002](tasks/MILI-S3-002.md) | 三上自然（康軒）第三、四單元 | 閃卡 28、測驗 62（含配對 5） | #8 `3b83993` | `merged` |
| [MILI-S3-003](tasks/MILI-S3-003.md) | 國語：一上（康軒）第 1–6 課、三上（南一）第 7–12 課 | 生字 164、語詞 60、題目 72（含排句子 12） | #9 `9269992` | `merged` |
| [MILI-S3-004](tasks/MILI-S3-004.md) | 全部題庫複查；社會、自然修正 31 題 | — | #10 `9115efe` | `merged` |
| [MILI-S3-006](tasks/MILI-S3-006.md) | 三上自然、社會（康軒）第一、二單元 | 閃卡 64、測驗 118（含配對 8） | #12 `64e19cb` | `merged` |
| [MILI-S3-007](tasks/MILI-S3-007.md) | 三上數學（翰林）第五～九單元 | 閃卡 40、測驗 229（含配對 9） | #13 `41fb15d` | `merged` |
| [MILI-S3-008](tasks/MILI-S3-008.md) | 一上數學（翰林）第六～九單元 | 閃卡 29、測驗 182（含配對 5） | #14 `ccdd3a8` | `merged` |
| [MILI-S3-009](tasks/MILI-S3-009.md) | 三上自然（康軒）第三、四單元補題 | 閃卡 +28、測驗 +88（含配對 +7） | #15 `029a9e6` | `merged` |

尚未處理：

- 非作者審查：#8 經 ChatGPT 審查通過；#13、#14、#15 經 Codex 審查與複審通過；#7、#10、#12 沒有非作者審查；#9 的最後版本未經 ChatGPT 複審。
- ID Lock 未登錄（`update-lock` 未實作）。
- PR #3（`2454413`）的驗證器不支援 `matching`、`ordering`；`cloze-pick`、`zhuyin-to-char` 出題規則未實作。
- 尚無題庫：三上國語第 1–6 課（一上國語全冊 6 課已完成，不含首冊注音）；三上數學第一～四單元、一上數學第一～五單元。
- 數學不在 `V2_PRODUCT_SPEC.md` §3 的範圍內，是否列入由 Ivor 決定（見 MILI-S3-007 待確認 2）。
- 遊戲（ivor-quest）尚未使用這批新題庫；更新前先看 MILI-S3-007 任務檔的「給遊戲端的注意事項」。
- 改為 `done` 前，需要 Ivor 確認已對照課本抽查。
