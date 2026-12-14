# 實作中發現的事項

規格已凍結（最終審查 commit `75d7734`）。實作時發現與現行程式不一致的地方記在這裡，**不直接修改規格**，等家長或審查者決定。

## F-1：寫字練習一定要先「看答案」才能自評（2-0 產生 F-02 時發現）

**現行程式（commit 9dcf568，`apps/guoyu/app.template.html`）**：
- 寫字畫面的「我寫對了」「寫錯了」放在 `#writeJudge` 裡。
- 這個區塊只有在按了「看答案」（`#writePeekBtn`）之後才會出現（第 847、854 行）。
- 所以每一題寫字都會經過 `recordPeek`，自評時 `peeked = true`，**永遠不會給星星**。

**規格目前的寫法**：
- DATA_MIGRATION_SPEC §2.4 把寫字的「我寫對了／寫錯了（沒看答案）」歸到 `selfKnownCount`、`selfWeakCount`，並寫「給星星：是」。
- TEST_STRATEGY T-RULE-05 寫「沒看：`selfKnownCount`／`selfWeakCount`，寫對了給星星」。

**影響**：
- 現行程式根本走不到這兩條路徑，所以不影響移轉和舊資料。
- 但如果 2-2 照規格寫測試，T-RULE-05 的「沒看」案例在現行 UI 中無法操作。
- 規格「不改變答題與星星規則」的要求本身沒有問題，只是這兩處的描述與實際程式不符。

**建議（待確認）**：
- 規格改為：寫字練習的自評一律記為 `peekSelfKnownCount`／`peekSelfWeakCount`，並加 `peekCount`，不給星星，與現行程式相同。
- T-RULE-05 改為驗證這個行為。
- `selfKnownCount`、`selfWeakCount` 仍保留給閃卡使用。

F-02 已經依照現行程式的實際行為產生（寫字都先按「看答案」），不受影響。
