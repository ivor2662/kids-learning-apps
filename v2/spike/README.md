# 米粒學堂 V2 — 階段 1 技術驗證（丟棄式）

這個資料夾只用來驗證 iPad 上的技術前提，**不是正式程式**，驗證完成後不會沿用到正式結構。結果記錄在 [docs/V2_SPIKE_REPORT.md](../../docs/V2_SPIKE_REPORT.md)。

## 內容

| 路徑 | 說明 |
| --- | --- |
| `src/size/` | 驗證 1：用四科規模的假資料量測檔案大小與開啟速度 |
| `src/tools/` | 驗證 2：儲存、孩子資料隔離、離線、寫字板（Pointer Events）、語音、相容性、備份、hash |
| `src/shared/` | 兩頁共用：結果紀錄、判定按鈕、複製與上傳結果、樣式 |
| `scripts/build.mjs` | esbuild 打包（target es2020）、產生假資料、取字型子集、組成單一 HTML |
| `scripts/font_subset.py` | 正楷體子集（沿用 V1 規則：保留注音與直排、排除 emoji 字元） |
| `scripts/e2e.py` | Chromium 自動化測試（WebKit 在此環境無法安裝） |

## 指令

```bash
cd v2/spike
npm install
pip install fonttools brotli playwright   # 第一次
npm run fetch-font                        # 下載全字庫正楷體到 fonts/（不進 Git）
npm run build                             # 輸出 dist/spike-size.html、dist/spike-tools.html
npm test                                  # Chromium 自動化測試，截圖在 dist/shots/
```
