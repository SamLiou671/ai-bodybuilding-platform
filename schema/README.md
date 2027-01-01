# schema

整個專案的資料定義。Android 和後端都以這裡為準，不各自另外定義。狀態：**草案，待確認**。

| 路徑 | 內容 |
|---|---|
| `database/001_initial.sql` | SQLite 資料表 |
| `fields/registry.json` | 語音意圖清單與優先順序 |
| `fields/{intent}.json` | 每個意圖的欄位：型別、單位、範圍、必填、對應的資料表欄位 |
| `database/column_names.json` | 欄位的中文說明，用來產生資料字典 |
| `api/openapi.yaml`、`api/examples/` | 後端 API 格式與範例 |
| `testdata/voice_sentences.csv` | 50 句語音測試與正確答案（虛構） |
| `rules/prep_rules.json` | 備賽判斷順序與可調整的門檻 |
| `rules/reminders.json` | 每日提醒項目與完成條件 |
| `rules/safety.json` | 警示症狀與就醫提醒文字 |
| `reference/` | 計算公式的參考程式與核對案例 |
| `seed/*.csv` | 10 類肌群、14 個姿勢、35 個動作、次要肌群 |
| `tests/` | 檢查以上內容是否一致 |

## 執行測試

需要 Python 3.9 以上，不必安裝其他套件：

```
python -m unittest discover -s schema/tests -v
```

## 怎麼改

1. 還沒有正式版 App 時，直接改 `001_initial.sql`。
2. App 開始存真實資料後，不再改舊檔，改為新增 `002_說明.sql`，並寫對應的 Room migration。
3. 改欄位時，同時改 `database`、`fields`，執行 `python scripts/gen_data_docs.py`，再跑測試。
4. 改 `fields` 的必填、單位或範圍時，把該檔與 `registry.json` 的 `version` 都加 1。API 的 `schema_version` 用的是 `registry.json` 的版本。

## 給 Android 的提醒

- Room 不支援 `CHECK` 條件，範圍檢查要在驗證模組和寫入前各做一次。
- 為了相容 Android 9，不使用 `STRICT`、`UPSERT` 和 generated column。

## `fields` 的特殊設定

| 設定 | 意思 |
|---|---|
| `repeating` | 這些欄位可以有多組，例如每組重量不同 |
| `allow_partial` | 必填沒填齊也能先存，並標示未完成 |
| `min_optional_fields` | 選填欄位至少要有幾個 |

## 資料表分組

| 群組 | 資料表 |
|---|---|
| 選手與參考 | `athletes`、`muscle_groups`、`exercises`、`exercise_secondary_muscles`、`poses` |
| 訓練 | `workout_sessions` → `exercise_entries` → `exercise_sets` |
| 身體 | `body_compositions`、`body_measurements`、`skinfold_records` |
| 恢復與健康 | `daily_checkins` → `daily_symptoms`、`recovery_metrics`、`vital_records`、`water_response_records` |
| 營養 | `foods`、`food_portions`、`meals` → `meal_items`、`daily_nutrition_totals`、`nutrition_targets` |
| 每週與備賽 | `weekly_checkins` → `checkin_photos`、`prep_suggestions` |
| 備忘錄 | `memos` |
| 每日提醒 | `reminder_settings`、`reminder_times`、`reminder_skips` |
| Posing 與比賽 | `posing_practices`、`competitions` |
| 語音 | `voice_sessions` → `voice_transcripts`、`voice_parsed_records` → `voice_confirmation_logs`、`provider_preferences` |
| 匯入 | `import_batches` → `import_id_map` |

血壓、恢復數據、皮脂和比賽的畫面排在第二版，但資料表第一版就要建，否則舊資料匯入時會遺失。
