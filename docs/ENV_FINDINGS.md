# 環境探針結果

依 [TEST_STRATEGY.md](TEST_STRATEGY.md) §3.3 執行，依 §3.4 判讀。**尚未填寫**：等家長在 iPad 上執行探針後，把報告貼回對話，再整理到這裡。

| 探針 | 網址 | 版本 |
| --- | --- | --- |
| A | https://claude.ai/artifact/G8cAZaKyVwcocc7YUKX9Bo | 61f2202 |
| B | https://claude.ai/artifact/QT4qFpLJr4h66YxLLjuWNj | 61f2202 |

**2026-12-15 實機發現（探針執行前）**：
- 探針宣告 `downloads` 能力之後，執行環境版本升到 `0.2.110`。家長的 iPad 在 Claude App 中開啟時顯示「不支援此瀏覽器，請更新至 iPadOS 26.2 或更新版本」（截圖存於對話中）。
- 四個 App 的版本是 `0.0.0`，沒有這個限制，所以能正常開啟。
- 處理：已移除兩個探針的能力宣告，並以 `contract 0.0.0` 重新發布，網址不變。探針中的「Claude 存檔能力」按鈕現在會顯示不可用，這是預期結果。
- **對 2-1 的影響**：在這台 iPad 升級到 iPadOS 26.2 之前，**任何宣告能力的頁面都打不開**。所以 2-1 不能依賴 `downloads` 能力，App 也不能加上任何能力宣告，否則孩子會打不開。
  - 備份以「複製備份文字」為主。
  - 依發布規範，一般下載與 Web Share 在 Claude 頁面中也會被拒絕。
  - 實際結果以探針報告為準。
- 這台 iPad 的 iPadOS 版本：【待家長填寫】依發布規範，Claude 頁面中的 `alert`、`confirm`、`prompt`、一般下載、讀取剪貼簿、Web Share 都會被拒絕；探針要確認 iPad 上的 Claude App 是否也是如此。

| 項目 | Claude App | Safari |
| --- | --- | --- |
| 探針版本 | | |
| Claude App 版本 ／ iPadOS 版本 | | |
| origin（A ／ B） | | |
| 在最上層視窗 | | |
| 看得到 App 的 key | | |
| A、B 互相看得到 | | |
| 判定 | H1 ／ H2 ／ H3 | |
| confirm ／ prompt ／ alert | | |
| 一般下載 ／ Claude 存檔能力 ／ 分享 ／ 選檔 ／ 剪貼簿 | | |
| zh-TW 語音 | | |
| Pencil（touchType、force） | | |
| 視窗：直向 ／ 橫向 visualViewport | | |
| 第 1 天造訪紀錄 | | |
| 第 8 天造訪紀錄 | 還在 ／ 持久化失敗（原因未判定） | |

第 8 天期間有沒有更新 App、更新 iPadOS、清除網站資料、登出或換帳號：
