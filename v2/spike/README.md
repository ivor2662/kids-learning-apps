# 米粒學堂 V2 — 階段 1 技術驗證（丟棄式）

這個資料夾只用來驗證 iPad 上的技術前提，**不是正式程式**，驗證完成後不會沿用到正式結構。結果記錄在 [docs/V2_SPIKE_REPORT.md](../../docs/V2_SPIKE_REPORT.md)。

## 內容

| 路徑 | 說明 |
| --- | --- |
| `src/size/` | 驗證 1：用四科規模的假資料量測檔案大小與開啟速度 |
| `src/tools/` | 驗證 2：儲存、孩子資料隔離、離線、寫字板（Pointer Events）、語音、相容性、備份、hash |
| `src/shared/` | 兩頁共用：結果紀錄、判定按鈕、複製結果、樣式 |
| `scripts/build.mjs` | esbuild 打包（target es2020）、產生假資料、取字型子集、組成單一 HTML |
| `scripts/font_subset.py` | 正楷體子集（沿用 V1 規則：保留注音與直排、排除 emoji 字元） |
| `scripts/e2e.py` | Chromium 自動化測試（可指定 CHROMIUM_PATH） |

## 指令

```bash
cd v2/spike
npm ci
pip install fonttools brotli playwright   # 第一次
npm run fetch-font                        # 下載全字庫正楷體到 fonts/（不進 Git）
npm run build                             # 輸出 dist/spike-size.html、dist/spike-tools.html
npm test                                  # Chromium 自動化測試，截圖在 dist/shots/
```

## 獨立 PWA 驗證

安裝 Playwright 後執行 `python3 -m playwright install chromium`，或將 CHROMIUM_PATH 設為現有 Chromium 執行檔。建置後另跑 `python3 scripts/pwa_test.py`，會以暫存副本測試安裝失敗、離線重開與跨版本資料保留。故意請求 absent.html 時預期收到 404。

在本機以 `python3 -m http.server 8080 --bind 127.0.0.1 --directory dist` 啟動，開啟 http://127.0.0.1:8080/spike-size.html 。直接開檔無法測離線快取。

iPad 測試需要經授權的 HTTPS 站點。從 Git checkout 建置，確認版本非 dev。只取 dist 下的 spike-size.html、spike-tools.html、app.webmanifest、icon.svg、pwa.js、sw.js，部署於同一固定子目錄。避免發布測試截圖與報告。安裝入口為 spike-size.html。發布前先確認字型授權標示與現有網站內容。

字型來源為國發會全字庫正楷體（政府資料開放授權條款第 1 版），測試頁使用子集。

## 測速回歸

建置後執行 `python -m playwright install --with-deps chromium webkit` 安裝兩個引擎與系統相依套件，再分別執行 `python scripts/size_test.py chromium` 與 `python scripts/size_test.py webkit`。使用自備執行檔時可指定 CHROMIUM_PATH 或 WEBKIT_PATH。測試使用獨立瀏覽器環境與本機 HTTP，五次導覽只驗證統計流程。未滿五筆時 passTime 為 null。
