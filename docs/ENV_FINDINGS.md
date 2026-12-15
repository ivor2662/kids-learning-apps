# 環境探針結果

依 [TEST_STRATEGY.md](TEST_STRATEGY.md) §3.3 執行，依 §3.4 判讀。**尚未填寫**：等家長在 iPad 上執行探針後，把報告貼回對話，再整理到這裡。

| 探針 | 網址 | 版本 |
| --- | --- | --- |
| A | https://claude.ai/artifact/G8cAZaKyVwcocc7YUKX9Bo | 61f2202 |
| B | https://claude.ai/artifact/QT4qFpLJr4h66YxLLjuWNj | 61f2202 |

## 2026-12-15 實機發現：這台 iPad 目前打不開任何 Claude 頁面

**裝置**：iPad Air（第 3 代，A12），iPadOS **18.7.8**。

**觀察**（家長實機操作，截圖保存在對話中；截圖含其他對話標題，所以不放進 repo）：

| 時間 | 頁面 | contract | 環境 | 結果 |
| --- | --- | --- | --- | --- |
| 21:11 | 探針 A（已宣告 `downloads`） | 0.2.110 | Claude App | 「不支援此瀏覽器，請更新至 iPadOS 26.2 或更新版本」 |
| 21:14 | 探針 A（已移除宣告，contract 0.0.0） | 0.0.0 | Claude App | 同上 |
| 21:18 | 國語 App（12/8 發布，從未宣告能力） | 0.0.0 | Claude App | 同上 |
| 21:18 | 相容性測試頁（只有一行字，當天新發布） | 0.0.0 | Claude App | 同上 |
| 21:18 | 探針 A（再次重新發布，已刪除 `claude.use` 程式碼） | 0.0.0 | Claude App | 同上 |
| 22:41 | 國語 App | 0.0.0 | **iPad Safari**（claude.ai 網頁版） | 同上 |

**結論**：
- Claude 的成品頁面現在要求 **iPadOS 26.2 以上**，與頁面內容、contract 版本、有沒有宣告能力都無關；Claude App 與 Safari 都一樣。
- 所以孩子目前**無法在這台 iPad 上使用國語、自然、社會三個 App**。
- 已經存在 Claude App 裡的學習紀錄，因為 App 打不開，**目前無法讀取或匯出**。

**更正**：本文件先前寫「宣告 `downloads` 能力才會要求 iPadOS 26.2」，已經被上表推翻，予以刪除。不過「App 不得宣告能力」這條限制，在 iPad 更新前仍有參考價值，見 [ARCH_CHANGE_PROPOSAL.md](ARCH_CHANGE_PROPOSAL.md)。

**沒有找到官方說明**：網路搜尋沒有找到 Anthropic 說明這項系統版本需求的公告。以上結論只根據實機觀察。

**探針的狀態**：探針要等 iPad 能開啟 Claude 頁面才能執行（取決於 ARCH_CHANGE_PROPOSAL 的決定）。依發布規範，Claude 頁面中的 `alert`、`confirm`、`prompt`、一般下載、讀取剪貼簿、Web Share 都會被拒絕；探針會實測 iPad 上是否也是如此。

## 探針報告（尚未取得）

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
