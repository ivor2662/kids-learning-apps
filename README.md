# 國小學習 App

家中兩個孩子（一年級、三年級）在 iPad 上用的課後複習 App。每個 App 是一個可離線使用的單檔 HTML，進度存在 iPad 的瀏覽器裡。

- 系統規劃書：[Google 文件](https://docs.google.com/document/d/1tlyZmiFtpCiKmLK2ZTCddgVrlyoCl8yOA9GqCwfvuqU/edit)
- 實機測試清單：[docs/TESTING.md](docs/TESTING.md)
- 變更紀錄：[CHANGELOG.md](CHANGELOG.md)

## App 一覽

| 資料夾 | App | 對象與教材 | 發布頁面 |
| --- | --- | --- | --- |
| `apps/guoyu` | 國語練習 | 一年級康軒一上第 2–4 課；三年級南一三上第 8–12 課 | [開啟](https://claude.ai/artifact/3myCrd86PsTABcPystyNmm) |
| `apps/ziran` | 自然練習 | 三年級康軒三上四個單元 | [開啟](https://claude.ai/artifact/XTRmLb8YL8iKxPr5k8YZ2q) |
| `apps/shehui` | 社會練習 | 三年級康軒三上四個單元 | [開啟](https://claude.ai/artifact/7fzBG9Bj7eK1ehuzZnAuTH) |
| `apps/lesson10` | 第十課試作版 | 南一三上第 10 課（已併入國語） | [開啟](https://claude.ai/artifact/75kmg6C2numSL3Ep64KtAE) |

## 目錄結構

```
apps/<名稱>/
  app.template.html   樣板：教材 DATA、畫面、程式都在這個檔
  app.json            輸出檔名、標題、內嵌字型名稱
scripts/
  fetch-font.sh       下載全字庫正楷體到 fonts/（約 32 MB，不進 Git）
  build.py            切字型子集、內嵌，輸出 dist/*.html
  smoke_test.py       無頭瀏覽器冒煙測試
  build_probe.py      建置環境探針 A、B（dist/probe/）
  validate_content.py 教材與規格檢查（題目 ID、Schema、跨文件一致性）
  run_tests.py        執行全部測試，輸出 test-output/report.md
tools/env-probe/      環境探針（不讀取學習紀錄內容的獨立頁面）
tests/
  unit/               Node 單元測試（node --test）
  integration/        Playwright 整合測試（探針、Fixture 載入、T-REG 回歸）
  fixtures/           v1 資料的 Fixture（F-xx）與產生劇本
  regression/         T-REG 擷取工具與本批次允許的畫面變更
  baseline/           commit 9dcf568 的 DOM 快照與版面量測（不含圖片）
docs/TESTING.md       iPad 實機測試清單
dist/                 建置產物（不進 Git）
```

## 開發流程

```bash
pip install fonttools brotli playwright
python3 -m playwright install chromium
bash scripts/fetch-font.sh        # 第一次才需要

# 1. 改 apps/<名稱>/app.template.html
# 2. 建置（改了任何畫面文字都要重建，字型子集才會包含新字）
python3 scripts/build.py          # 全部；或 python3 scripts/build.py guoyu
# 3. 測試（含冒煙測試、教材檢查、回歸比對；約 5 分鐘）
pip install pytest jsonschema pillow
python3 scripts/run_tests.py      # 或 --fast 略過回歸比對
# 4. 把 dist/<輸出檔>.html 發布到原本的頁面（網址不變，孩子的進度保留）
# 5. 照 docs/TESTING.md 在 iPad 實機確認
# 6. 在 CHANGELOG.md 記一行，commit
```

## 開發約定

- 教材只放查證過的內容，查不到的標【待確認】；寫明學年度與版本。
- 自然、社會重點用自己的話整理；圖片只用自繪 SVG 或 emoji。
- 不用 inline onclick；函式名不用 write、open、close、clear。
- 不用 aspect-ratio；寫字格寬高直接設 `min(92vw, 62vh, 520px)`。
- 觸控筆模式用 Touch Events（`passive:false`），只認 `touchType === "stylus"`。
- 顏色全用 CSS 變數，深淺色只換變數值。
- 字型沒有的字（例如 ①）不要用在畫面上，改寫成「1 號」。

## 授權

字型：全字庫正楷體，國家發展委員會提供，依政府資料開放授權條款第 1 版使用。
教材內容僅供家庭自用，請勿公開散布。
