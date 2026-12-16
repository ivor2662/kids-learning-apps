# 專案背景與文件索引

| 項目 | 內容 |
| --- | --- |
| 盤點日期 | 2026-12-16 |
| 盤點基準 | `main` @ `d31ca10`；所有遠端分支與 PR #1–#3 |
| 任務 | `MILI-M0-001` |

## 1. 專案背景

- **米粒學堂**：給家中兩個孩子在 iPad 上使用的離線學習複習 App。115-1 學期時一年級（國語，康軒一上）、三年級（國語南一、自然與社會康軒）。數學不在第一版範圍。
- **使用裝置**：一台共用的 iPad Air（第 3 代），iPadOS 18.7.8，搭配第一代 Apple Pencil。
- **V1**：`apps/` 底下四個單檔 HTML，發布在 Claude artifact。保留不動，只作參考。
- **V2**：重新架構。題庫 JSON 與程式分離，共用核心，發布為獨立 HTML。設計文件 v0.3.1 已核可（PR #1）。
- **公開 repo**：`ivor2662/kids-learning-apps` 是 public。
- 產品範圍與優先級以 [V2_PRODUCT_SPEC.md §3–§4](../V2_PRODUCT_SPEC.md) 為準，本檔不重述。

## 2. 正式文件（`main`，具約束力）

| 文件 | 版本 | 內容 | 何時讀 |
| --- | --- | --- | --- |
| [V2_PRODUCT_SPEC.md](../V2_PRODUCT_SPEC.md) | v0.3.1 | 範圍、P0／P1／P2、非功能需求、教材著作權規則（§6） | 任何功能工作之前 |
| [V2_ARCHITECTURE.md](../V2_ARCHITECTURE.md) | v0.3.1 | 決策 D1–D11、目錄結構、引擎、寫字板（§4.6）、儲存、建置、ID Lock（§6.3）、測試 | 寫程式之前 |
| [V2_QUESTION_SCHEMA.md](../V2_QUESTION_SCHEMA.md) | v0.3.1 | 題目格式、questionId 規則、配對計分（§5.3） | 處理題庫或題型時 |
| [V2_UI_FLOW.md](../V2_UI_FLOW.md) | v0.3.1 | 畫面流程與各元素優先級 | 做畫面時 |
| [V2_ROADMAP.md](../V2_ROADMAP.md) | v0.3.1 | 階段 0–7、技術驗證項目、完成條件 | 規劃任務時 |
| [README.md](../../README.md) | — | V1 說明、建置流程、開發約定 | 碰 V1 之前（通常不碰） |
| [CHANGELOG.md](../../CHANGELOG.md) | — | V1 發布紀錄 | — |
| [TESTING.md](../TESTING.md) | — | V1 iPad 實機測試清單 | — |

**審查紀錄**：已核可的決策寫在各文件的「審查結論」段落，例如 [V2_ARCHITECTURE.md §9](../V2_ARCHITECTURE.md)、[V2_UI_FLOW.md §8](../V2_UI_FLOW.md)；PR #1 的討論過程不另存。

## 3. 審查中的提案（未合併，不具約束力）

| 來源 | 內容 | 狀態 |
| --- | --- | --- |
| [PR #2](https://github.com/ivor2662/kids-learning-apps/pull/2)（`v2-spike` → `main`） | 階段 1 技術驗證程式；設計文件 **v0.4 草案（改為獨立 PWA）**；[V2_SPIKE_REPORT.md](https://github.com/ivor2662/kids-learning-apps/blob/v2-spike/docs/V2_SPIKE_REPORT.md)、[V2_HANDOFF.md](https://github.com/ivor2662/kids-learning-apps/blob/v2-spike/docs/V2_HANDOFF.md)；CI workflow | 開啟中，待審查與 Ivor 核可 |
| [PR #3](https://github.com/ivor2662/kids-learning-apps/pull/3)（`v2-core` → `v2-spike`） | 階段 2 作答引擎、進度、JSON 備份核心 | 開啟中；堆疊在 PR #2 上 |
| 分支 [`docs/arch-change-proposal`](https://github.com/ivor2662/kids-learning-apps/tree/docs/arch-change-proposal)（無 PR） | [ARCH_CHANGE_PROPOSAL.md](https://github.com/ivor2662/kids-learning-apps/blob/docs/arch-change-proposal/docs/ARCH_CHANGE_PROPOSAL.md)：Claude artifact 頁面要求 iPadOS 26.2，提出 U／B／A／D 四個方案；[ENV_FINDINGS.md](https://github.com/ivor2662/kids-learning-apps/blob/docs/arch-change-proposal/docs/ENV_FINDINGS.md)：實機觀察 | 提案，未開 PR【待確認：是否已被 PR #2 的 PWA 方向取代】 |

v0.4 草案對已核可的 v0.3.1 有兩項重大變更：交付方式從 Claude artifact 改為獨立 PWA；手動備份從 P1 提前到 P0。兩項都要 Ivor 核可並合併 PR #2 後才生效。

## 4. 歷史與參考（V1 時期，未合併）

| 分支 | 內容 | 狀態 |
| --- | --- | --- |
| [`docs/phase1-review`](https://github.com/ivor2662/kids-learning-apps/tree/docs/phase1-review) | V1 的架構、技術債、產品、UX 審查與獨立審查報告 | 參考；V2 設計時已吸收部分結論【待確認是否封存】 |
| [`docs/phase2-plan`](https://github.com/ivor2662/kids-learning-apps/tree/docs/phase2-plan) | V1 第二階段計畫、測試策略、資料移轉 schema | 參考；V2 已決定不移轉 V1 進度，移轉相關內容不適用【待確認是否封存】 |
| [`phase2/2-0`](https://github.com/ivor2662/kids-learning-apps/tree/phase2/2-0) | 環境探針與測試骨架 | 參考【待確認】 |
| [`v2-design`](https://github.com/ivor2662/kids-learning-apps/tree/v2-design) | PR #1 的來源分支 | 已合併，可封存 |

## 5. 部署現況

| 管道 | 現況 |
| --- | --- |
| Claude artifact | V1 頁面與先前的 V2 驗證頁。依 ENV_FINDINGS，目前在孩子的 iPad（iPadOS 18.7.8）上打不開 |
| `gh-pages` 分支 | 有 2026-12-16 推送的 V2 驗證頁（`v2/spike/`）。repo 是公開的，若 Pages 已啟用即為公開網站【待確認：Pages 是否啟用、是否經 Ivor 授權】 |

## 6. 角色歷程

| 時間 | 安排 | 依據 |
| --- | --- | --- |
| 2026-12-15 | Claude 撰寫 V2 設計文件；ChatGPT 擔任審查 | PR #1 |
| 2026-12-16 凌晨 | Codex 接手開發，Claude 改任審查 | `v2-spike` 上的 V2_HANDOFF.md |
| 2026-12-16 起 | Claude 為 Architect／Planner；Muse 為 Developer／Tester；ChatGPT 為 Independent Reviewer | `MILI-M0-001`，PR #4 合併（`5463020`），已生效 |

`v2-spike` 上 V2_HANDOFF.md 仍寫 Codex 負責開發，與 [ROLES.md](ROLES.md) 不一致；是否請 PR #2 同步修改【待確認】。
