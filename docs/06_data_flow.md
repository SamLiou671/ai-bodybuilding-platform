# 06 資料流程圖

- 階段：Phase 1 需求分析 · 日期：2026-12-31 · 狀態：已確認（2026-12-31）
- 圖例：方框 = 外部對象，圓角 = 處理，圓柱 = 資料

## 1. DFD Level 0

```mermaid
flowchart LR
  athlete["選手"]
  stt["語音轉文字服務"]
  claude["Claude API"]
  other["其他 AI App"]
  legacy["舊系統"]
  tfda["食藥署資料集"]
  sys(("0<br/>AI 健美管理平台"))
  athlete -->|"錄音、表單、確認"| sys
  sys -->|"預覽、分析、提醒、CSV、備份"| athlete
  sys -->|"音訊"| stt
  stt -->|"文字"| sys
  sys -->|"文字、欄位 Schema"| claude
  claude -->|"JSON"| sys
  other -->|"分享文字"| sys
  legacy -->|"JSON、Excel、CSV"| sys
  tfda -->|"食物營養資料"| sys
```

## 2. DFD Level 1

```mermaid
flowchart TB
  athlete["選手"]
  ext["語音轉文字服務、Claude API"]
  other["其他 AI App"]
  legacy["舊系統"]
  tfda["食藥署資料集"]
  P1("1 語音解析")
  P2("2 驗證與確認")
  P3("3 手動記錄")
  P4("4 計算與分析")
  P5("5 提醒判斷")
  P6("6 匯入")
  P7("7 匯出與備份")
  D1[("D1 正式紀錄")]
  D2[("D2 語音與待確認")]
  D3[("D3 參考資料與規則")]
  D4[("D4 設定")]
  athlete -->|"錄音"| P1
  other -->|"文字"| P1
  P1 <-->|"音訊、文字、JSON"| ext
  P1 -->|"待確認紀錄"| D2
  D2 --> P2
  D3 -->|"欄位 Schema"| P2
  P2 <-->|"預覽、確認"| athlete
  P2 -->|"已確認"| D1
  athlete -->|"表單"| P3
  D3 -->|"動作、食物、姿勢"| P3
  P3 --> D1
  D1 --> P4
  D3 -->|"計算規則"| P4
  P4 -->|"首頁、趨勢、月曆"| athlete
  D1 --> P5
  D4 -->|"提醒時間與項目"| P5
  P5 -->|"未完成清單、通知"| athlete
  legacy --> P6
  athlete -->|"衝突選擇"| P6
  P6 --> D1
  tfda --> D3
  D1 --> P7
  P7 -->|"CSV、備份檔"| athlete
  athlete -->|"備份檔"| P7
  P7 -->|"還原"| D1
```

只有處理 2、3、6、7 可以寫入正式紀錄，而且都要經過使用者確認。

## 3. 處理 1 與 2 的細部（語音）

```mermaid
flowchart LR
  audio["錄音"] --> P11("1.1 檢查音檔")
  P11 --> P12("1.2 轉錄")
  P12 --> D21[("轉錄文字")]
  text["分享文字"] --> D21
  D21 --> P13("1.3 判斷意圖、拆分")
  P13 --> P14("1.4 抽取欄位")
  P14 --> P21("2.1 對應與驗證")
  D3[("欄位 Schema")] --> P14
  D3 --> P21
  P21 --> D22[("待確認紀錄")]
  D22 --> P22("2.2 預覽與修改")
  P22 --> P23("2.3 檢查重複")
  P23 --> P24("2.4 寫入")
  P24 --> D1[("正式紀錄")]
  P22 --> D23[("確認紀錄")]
```

| 處理 | 在哪裡執行 | 需要網路 |
|---|---|---|
| 1.1 檢查音檔 | 手機 | 否 |
| 1.2 轉錄 | 後端 → 語音轉文字服務 | 是 |
| 1.3、1.4 意圖與欄位 | 後端 → Claude API | 是 |
| 2.1 到 2.4 | 手機 | 否 |

## 4. 資料儲存對應

| 編號 | 內容 | 資料表 |
|---|---|---|
| D1 | 訓練 | `workout_sessions`、`exercise_entries`、`exercise_sets` |
| D1 | 身體 | `body_compositions`、`body_measurements`、`skinfold_records` |
| D1 | 恢復與健康 | `daily_checkins`、`daily_symptoms`、`recovery_metrics`、`vital_records`、`water_response_records` |
| D1 | 飲食 | `meals`、`meal_items`、`daily_nutrition_totals`、`nutrition_targets` |
| D1 | 其他 | `athletes`、`memos`、`posing_practices`、`competitions`、`weekly_checkins`、`checkin_photos`、`prep_suggestions` |
| D2 | 語音與待確認 | `voice_sessions`、`voice_transcripts`、`voice_parsed_records`、`voice_confirmation_logs` |
| D3 | 參考資料 | `muscle_groups`、`exercises`、`exercise_secondary_muscles`、`poses`、`foods`、`food_portions` |
| D4 | 設定與匯入紀錄 | `reminder_settings`、`reminder_times`、`reminder_skips`、`provider_preferences`、`import_batches`、`import_id_map` |

## 5. 離開手機的資料

| 資料 | 送到哪裡 | 何時 | 保存 |
|---|---|---|---|
| 音訊 | 後端 → 語音轉文字服務 | 按停止或重試後 | 後端不保存；服務端見[語音整合](13_voice_integration.md)第 9 節 |
| 轉錄文字、欄位 Schema、當天日期 | 後端 → Claude API | 按「解析成欄位」後 | 後端不保存；服務端見[語音整合](13_voice_integration.md)第 9 節 |
| 待確認的那一筆 | 後端 → Claude API | 使用語音更正時 | 同上 |
| CSV、備份檔 | 使用者選的位置 | 使用者匯出時 | 由使用者保管 |

體重、血壓、照片等既有紀錄**不會**自動離開手機。使用者自己說出口的內容，會包含在音訊與文字中。
