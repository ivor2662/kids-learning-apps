# 環境探針結果

依 [TEST_STRATEGY.md](TEST_STRATEGY.md) §3.3 執行，依 §3.4 判讀。**尚未填寫**：等家長在 iPad 上執行探針後，把報告貼回對話，再整理到這裡。

| 探針 | 網址 | 版本 |
| --- | --- | --- |
| A | https://claude.ai/artifact/G8cAZaKyVwcocc7YUKX9Bo | 61f2202 |
| B | https://claude.ai/artifact/QT4qFpLJr4h66YxLLjuWNj | 61f2202 |

兩個探針都宣告了 `downloads` 能力，用來測試 Claude 頁面能不能存檔。依發布規範，Claude 頁面中的 `alert`、`confirm`、`prompt`、一般下載、讀取剪貼簿、Web Share 都會被拒絕；探針要確認 iPad 上的 Claude App 是否也是如此。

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
