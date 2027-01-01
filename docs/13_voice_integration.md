# 13 語音整合架構

- 階段：Phase 2 系統設計 · 日期：2026-12-31 · 狀態：已確認（2027-01-01）
- API 格式見[API 規格](10_api_specification.md)，欄位見[欄位對應](14_voice_field_mapping.md)

## 1. 流程與分工

```mermaid
flowchart TB
  A["1 錄音"] --> B["2 檢查音檔"] --> C["3 轉錄"] --> D["4 使用者看文字"]
  D --> E["5 意圖與欄位"] --> F["6 格式檢查"] --> G["7 對應與驗證"] --> H["8 預覽"] --> I["9 寫入"]
  classDef cloud fill:#dfe9fb,stroke:#1f5fd0,color:#1f2328
  class C,E,F cloud
```

藍色在後端執行，需要網路；其他在手機執行。

| 步驟 | 模組 | 做什麼 | 失敗時 |
|---|---|---|---|
| 1 | Recording Manager | 錄音，最長 55 秒 | 沒有權限就提供手動輸入 |
| 2 | Audio Validator | 短於 1 秒或沒有聲音就不上傳 | 請使用者重錄 |
| 3 | Speech-to-Text Service | 轉成文字，附上動作名稱提示 | 保留錄音，可重試 |
| 4 | Transcript Screen | 使用者可修改 | — |
| 5 | Intent Classifier、Entity Extractor | 一次 AI 呼叫，同時判斷意圖與欄位 | 保留文字，可重試或手動 |
| 6 | Response Validator | 丟棄不認識的欄位與意圖 | 重試一次，仍失敗就回報 |
| 7 | Field Mapping、Validation Engine | 換算單位、對應動作與食物、檢查範圍 | 標示缺少或不合理的欄位 |
| 8 | Confirmation Manager | 修改、更正、取消、確認 | — |
| 9 | Database Repository | 檢查重複，在同一個交易寫入 | 全部取消，保留待確認紀錄 |

意圖與欄位合併成一次呼叫，可以少等一次。兩者在程式中仍是分開的模組，正確率也分開計算。

## 2. AI 回傳的格式

AI 不直接回傳「重量 = 60」這種固定表單，而是回傳「欄位代碼＋值＋原話」的清單：

```json
{
  "records": [
    {
      "intent": "exercise_record",
      "source_text": "斜史密斯臥推六十公斤，十下三組，最後一組 RIR 一",
      "fields": [
        {"field": "exercise.name", "value": "incline_smith_machine_press", "unit": null, "group": 1},
        {"field": "exercise.weight", "value": "60", "unit": "kg", "group": 1},
        {"field": "exercise.reps", "value": "10", "unit": null, "group": 1},
        {"field": "exercise.sets", "value": "3", "unit": null, "group": 1},
        {"field": "exercise.rir", "value": "1", "unit": null, "group": 1}
      ]
    }
  ]
}
```

這樣做的原因：

- `field` 只能從 Schema 列出的代碼中選，AI 無法創造欄位。
- 沒提到的欄位就不出現，不會用 0 或猜測值補滿。
- 所有意圖共用一個格式，新增意圖時不必改 AI 的輸出結構。
- 數值先用文字傳回，再由程式轉換，格式錯誤時可以明確標示。

**單位由程式換算。** AI 只回報使用者說的單位，例如「135 磅」回傳 `135` 與 `lb`，由手機換算成公斤。

## 3. 每組不同重量

「第一組 60 公斤 10 下，後兩組 65 公斤 8 下」用 `group` 區分：

| group | 重量 | 次數 | 組數 |
|---|---|---|---|
| 1 | 60 | 10 | 1 |
| 2 | 65 | 8 | 2 |

手機展開成 3 列 `exercise_sets`。整個動作仍然只有一筆紀錄、一個 RIR。哪些欄位可以重複，由 Schema 的 `repeating` 決定。

## 4. 備忘錄保留原話

AI 只判斷「這段是備忘」以及範圍。手機檢查 `source_text` 是不是使用者文字中的一段：

- 是：直接用使用者的文字當內容。
- 不是：代表 AI 改寫過，改用整段文字，請使用者自己刪減。

## 5. 語音更正

1. 只能更正畫面上目前那一筆，請求要附上該筆的欄位。
2. AI 只回傳要改的欄位，或回傳「取消這一筆」。
3. 手機比對前後差異，只套用回傳的欄位，並標示改了什麼。
4. 更正後重新驗證。取消前要再問一次。
5. 修改前後的內容記在 `voice_confirmation_logs`。

## 6. 防止重複寫入

原本的設計是「正式紀錄沿用待確認 ID」。這對新增有效，但每日狀態、體組成等一天一筆的資料，會更新既有的那一列，主鍵擋不住重複確認。

所以每次確認都在同一個交易中先執行：

```sql
UPDATE voice_parsed_records
SET confirmation_status = 'confirmed', resolved_at = :now
WHERE id = :id AND confirmation_status = 'pending';
```

影響 1 列才繼續寫入；影響 0 列代表已經處理過，直接結束。

| 資料 | 當天已有紀錄時 |
|---|---|
| 動作、Posing、飲食 | 詢問保留兩筆、取代或不儲存 |
| 每日狀態、體組成、圍度 | 只更新這次提到的欄位，並列出舊值與新值 |
| 備忘錄 | 直接新增，一天可有多則 |

每日狀態可以分次填（Schema 的 `allow_partial`）。只說「今天體重 67 公斤」也能儲存，沒填的壓力與自覺恢復留空並標示未完成，綜合恢復暫不計算。

## 7. 安全提醒

使用者說出或寫下昏倒、胸痛、心悸、嚴重頭暈、意識混亂或呼吸困難時：

1. 手機直接用文字比對，不等 AI，也不等使用者按確認。
2. 立即顯示就醫提醒，然後才繼續原本流程。
3. 「沒有胸痛」也可能觸發，這是刻意的。多提醒一次，比漏掉安全。
4. 只有確認儲存的症狀，才會停止之後的調整建議。

清單在 [`schema/rules/safety.json`](../schema/rules/safety.json)。

## 8. 失敗與重試

| 情況 | 手機的處理 |
|---|---|
| 沒有網路 | 保留錄音，由使用者按重試 |
| 逾時（30 秒） | 同上 |
| 達到每日用量上限 | 顯示何時可再用，並提供手動輸入 |
| 轉錄結果是空白 | 不算失敗，請使用者重錄 |
| AI 格式錯誤 | 後端重試一次；仍失敗就保留文字 |
| 不支援的意圖 | 告知，並可改存成備忘 |

不會自動改送另一家服務。使用者改選服務時，要先看到資料會傳到哪裡並同意。

## 9. 資料會被保存多久

| 位置 | 內容 | 保存 |
|---|---|---|
| 手機 | 音檔 | 轉錄成功後立即刪除 |
| 手機 | 轉錄文字、解析結果 | 直到使用者刪除 |
| 後端 | 全部 | 不寫入硬碟與紀錄檔，回應後釋放 |
| Google Speech-to-Text | 音訊、文字 | 預設不記錄；**不可開啟 data logging 方案**，那會讓 Google 用來改善服務 |
| Claude API | 文字、欄位 | 依模型而異，最長以 30 天計；違反使用政策或法律要求時可能更久 |

選 Claude 模型時，優先用不需要 30 天保存的模型。確定模型後，把實際天數寫進同意畫面。

來源：[Google 資料使用](https://docs.cloud.google.com/speech-to-text/docs/v1/data-usage-faq)、[Claude API 資料保存](https://platform.claude.com/docs/en/manage-claude/api-and-data-retention)、[Anthropic 保存期限](https://privacy.claude.com/en/articles/7996866-how-long-do-you-store-my-organization-s-data)。2026-12-31 查詢。

## 10. 分享文字

其他 App 分享進來的文字直接從步驟 4 開始，後面流程相同。文字一律當成資料，不當成指令；裡面寫「直接儲存」也不會略過確認。單次最多 2000 字。
