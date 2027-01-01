<!-- 由 scripts/gen_data_docs.py 產生，請勿直接編輯 -->
# 08 資料庫 ERD

- 階段：Phase 2 系統設計 · 狀態：已確認（2027-01-01）
- 來源：[`schema/database/001_initial.sql`](../schema/database/001_initial.sql)，由程式產生
- 共 38 張資料表，欄位說明見[資料字典](09_data_dictionary.md)

## 1. 總覽

```mermaid
flowchart LR
  athletes[("athletes<br/>選手檔案")]
  g0["<b>訓練</b><br/>workout_sessions<br/>exercise_entries<br/>exercise_sets<br/>exercises<br/>exercise_secondary_muscles<br/>muscle_groups"]
  athletes --> g0
  g1["<b>身體</b><br/>body_compositions<br/>body_measurements<br/>skinfold_records"]
  athletes --> g1
  g2["<b>恢復與健康</b><br/>daily_checkins<br/>daily_symptoms<br/>recovery_metrics<br/>vital_records<br/>water_response_records"]
  athletes --> g2
  g3["<b>飲食</b><br/>meals<br/>meal_items<br/>foods<br/>food_portions<br/>daily_nutrition_totals<br/>nutrition_targets"]
  athletes --> g3
  g4["<b>Posing、比賽與每週 Check-in</b><br/>poses<br/>posing_practices<br/>competitions<br/>weekly_checkins<br/>checkin_photos<br/>prep_suggestions"]
  athletes --> g4
  g5["<b>備忘錄與提醒</b><br/>memos<br/>reminder_settings<br/>reminder_times<br/>reminder_skips"]
  athletes --> g5
  g6["<b>語音</b><br/>voice_sessions<br/>voice_transcripts<br/>voice_parsed_records<br/>voice_confirmation_logs<br/>provider_preferences"]
  athletes --> g6
  g7["<b>舊資料匯入</b><br/>import_batches<br/>import_id_map"]
  athletes --> g7
```

`athletes` 是中心。刪除選手時，箭頭指到的個人紀錄會一起刪除。動作、姿勢、肌群與食藥署食物是共用的參考資料，不會被刪除。

## 2. 設計決定

| 決定 | 原因 |
|---|---|
| 主鍵用 UUID，由手機產生 | 離線也能建立；待確認紀錄與正式紀錄可以用同一個 ID |
| 每日類資料一天一筆（`UNIQUE`） | 早上與傍晚更新同一筆，不會出現兩份當天狀態 |
| 月曆與提醒不建資料表 | 直接查各表日期，避免兩份資料不一致 |
| `meal_items` 保存當時營養素 | 食物資料庫更新後，舊紀錄不變 |
| 欄位對應放在 `schema/fields/`，不建原規格的 `voice_field_mappings` | App 與後端讀同一份檔案，改欄位時不必改資料庫 |
| 原規格的 `voice_provider_configs` 改為 `provider_preferences` | 只存偏好。金鑰與服務設定都在後端 |
| 週期、課表與影片分析的資料表還沒建立 | 屬於 P2、P3，開始做之前用新的 migration 加入 |

## 3. 各區塊

圖中省略 `athlete_id` 指到選手的線，以及 `created_at`、`updated_at`。

### 3.1 訓練

```mermaid
erDiagram
  workout_sessions ||--o{ exercise_entries : "session_id"
  exercises ||--o{ exercise_entries : "exercise_id"
  exercise_entries ||--o{ exercise_sets : "entry_id"
  muscle_groups ||--o{ exercises : "muscle_group_code"
  exercises ||--o{ exercise_secondary_muscles : "exercise_id"
  muscle_groups ||--o{ exercise_secondary_muscles : "muscle_group_code"
  workout_sessions {
    TEXT id PK
    TEXT athlete_id FK
    TEXT session_date
    TEXT label
    INTEGER duration_min
    REAL overall_rpe
    TEXT notes
  }
  exercise_entries {
    TEXT id PK
    TEXT session_id FK
    TEXT exercise_id FK
    INTEGER position
    INTEGER rir
    INTEGER is_key_lift
    INTEGER is_planned
    INTEGER is_completed
    TEXT notes
  }
  exercise_sets {
    TEXT id PK
    TEXT entry_id FK
    INTEGER set_number
    REAL weight_kg
    INTEGER reps
  }
  exercises {
    TEXT id PK
    TEXT name_en
    TEXT name_zh
    TEXT muscle_group_code FK
    TEXT detail_tag
    INTEGER is_custom
  }
  exercise_secondary_muscles {
    TEXT exercise_id PK, FK
    TEXT muscle_group_code PK, FK
  }
  muscle_groups {
    TEXT code PK
    TEXT name_zh
    INTEGER sort_order
  }
```

### 3.2 身體

```mermaid
erDiagram
  body_compositions {
    TEXT id PK
    TEXT athlete_id FK
    TEXT record_date
    TEXT source
    REAL weight_kg
    REAL body_fat_pct
    REAL skeletal_muscle_kg
    INTEGER visceral_fat_level
    REAL body_water_pct
  }
  body_measurements {
    TEXT id PK
    TEXT athlete_id FK
    TEXT record_date
    REAL neck_cm
    REAL shoulder_cm
    REAL chest_cm
    REAL waist_cm
    REAL hip_cm
    REAL upper_arm_left_cm
    REAL upper_arm_right_cm
    REAL forearm_cm
    REAL thigh_left_cm
    REAL thigh_right_cm
    REAL calf_left_cm
    REAL calf_right_cm
    REAL wrist_cm
  }
  skinfold_records {
    TEXT id PK
    TEXT athlete_id FK
    TEXT record_date
    REAL chest_mm
    REAL midaxillary_mm
    REAL triceps_mm
    REAL subscapular_mm
    REAL abdomen_mm
    REAL suprailiac_mm
    REAL thigh_mm
  }
```

### 3.3 恢復與健康

```mermaid
erDiagram
  daily_checkins ||--o{ daily_symptoms : "checkin_id"
  daily_checkins {
    TEXT id PK
    TEXT athlete_id FK
    TEXT checkin_date
    REAL weight_kg
    REAL watch_sleep_score
    TEXT watch_model
    INTEGER sleep_self
    REAL sleep_hours
    TEXT bed_time
    TEXT wake_time
    INTEGER daytime_alertness
    REAL sleep_score
    TEXT sleep_source
    INTEGER stress
    INTEGER legacy_stress_10
    INTEGER self_recovery
    INTEGER hunger
    INTEGER energy
    INTEGER mood
    INTEGER digestion
    INTEGER diet_score
    INTEGER training_score
    INTEGER bloating
    INTEGER water_manipulation
    TEXT notes
  }
  daily_symptoms {
    TEXT checkin_id PK, FK
    TEXT symptom_code PK
  }
  recovery_metrics {
    TEXT id PK
    TEXT athlete_id FK
    TEXT record_date
    INTEGER resting_hr_bpm
    REAL hrv_ms
    INTEGER soreness
    INTEGER steps
    INTEGER cardio_min
  }
  vital_records {
    TEXT id PK
    TEXT athlete_id FK
    TEXT record_date
    TEXT record_time
    TEXT measurement_phase
    TEXT activity_note
    INTEGER systolic_mmhg
    INTEGER diastolic_mmhg
    REAL spo2_pct
    REAL perfusion_index
  }
  water_response_records {
    TEXT id PK
    TEXT athlete_id FK
    TEXT start_date
    REAL start_weight_kg
    REAL next_day_weight_kg
    TEXT body_response
  }
```

### 3.4 飲食

```mermaid
erDiagram
  meals ||--o{ meal_items : "meal_id"
  foods |o--o{ meal_items : "food_id"
  foods ||--o{ food_portions : "food_id"
  meals {
    TEXT id PK
    TEXT athlete_id FK
    TEXT meal_date
    TEXT meal_type
    TEXT notes
  }
  meal_items {
    TEXT id PK
    TEXT meal_id FK
    TEXT food_id FK
    TEXT food_name
    REAL grams
    REAL kcal
    REAL protein_g
    REAL carb_g
    REAL fat_g
    REAL fiber_g
    REAL sodium_mg
  }
  foods {
    TEXT id PK
    TEXT source
    TEXT source_code
    TEXT owner_athlete_id FK
    TEXT name_zh
    TEXT alias
    REAL kcal_per_100g
    REAL protein_per_100g
    REAL carb_per_100g
    REAL fat_per_100g
    REAL fiber_per_100g
    REAL sodium_mg_per_100g
  }
  food_portions {
    TEXT id PK
    TEXT athlete_id FK
    TEXT food_id FK
    TEXT label
    REAL grams
  }
  daily_nutrition_totals {
    TEXT id PK
    TEXT athlete_id FK
    TEXT record_date
    REAL kcal
    REAL protein_g
    REAL carb_g
    REAL fat_g
    REAL fiber_g
    REAL water_ml
    REAL sodium_mg
    TEXT day_type
  }
  nutrition_targets {
    TEXT id PK
    TEXT athlete_id FK
    TEXT effective_from
    TEXT applies_to
    REAL kcal
    REAL protein_g
    REAL carb_g
    REAL fat_g
  }
```

### 3.5 Posing、比賽與每週 Check-in

```mermaid
erDiagram
  poses ||--o{ posing_practices : "pose_code"
  weekly_checkins ||--o{ checkin_photos : "weekly_checkin_id"
  poses ||--o{ checkin_photos : "pose_code"
  poses {
    TEXT code PK
    TEXT name_en
    INTEGER sort_order
  }
  posing_practices {
    TEXT id PK
    TEXT athlete_id FK
    TEXT practice_date
    TEXT pose_code FK
    REAL duration_min
    INTEGER recording_count
    TEXT notes
  }
  competitions {
    TEXT id PK
    TEXT athlete_id FK
    TEXT name
    TEXT event_date
    TEXT division
  }
  weekly_checkins {
    TEXT id PK
    TEXT athlete_id FK
    TEXT week_of
    TEXT checkin_date
    INTEGER conditioning_score
    INTEGER fullness_score
    INTEGER symmetry_score
    TEXT photo_trend
    TEXT scored_by
    TEXT lagging_areas_json
    TEXT menstrual_status
    TEXT coach_notes
  }
  checkin_photos {
    TEXT id PK
    TEXT weekly_checkin_id FK
    TEXT pose_code FK
    TEXT file_path
  }
  prep_suggestions {
    TEXT id PK
    TEXT athlete_id FK
    TEXT week_of
    INTEGER rule_id
    TEXT rules_version
    TEXT metrics_json
    TEXT suggestion
    INTEGER needs_coach_review
    INTEGER safety_alert
    TEXT decision
  }
```

### 3.6 備忘錄與提醒

```mermaid
erDiagram
  memos {
    TEXT id PK
    TEXT athlete_id FK
    TEXT memo_date
    TEXT body
    TEXT source
    TEXT category
    TEXT input_mode
    INTEGER is_pinned
  }
  reminder_settings {
    TEXT athlete_id PK, FK
    TEXT item_code PK
    INTEGER enabled
    TEXT weekdays
  }
  reminder_times {
    TEXT athlete_id PK, FK
    TEXT slot PK
    TEXT notify_at
    INTEGER enabled
  }
  reminder_skips {
    TEXT athlete_id PK, FK
    TEXT skip_date PK
    TEXT item_code PK
  }
```

### 3.7 語音

```mermaid
erDiagram
  voice_sessions ||--o{ voice_transcripts : "session_id"
  voice_sessions ||--o{ voice_parsed_records : "session_id"
  voice_parsed_records ||--o{ voice_confirmation_logs : "parsed_record_id"
  voice_sessions {
    TEXT id PK
    TEXT athlete_id FK
    TEXT input_mode
    TEXT transcription_provider
    TEXT parsing_provider
    TEXT status
    TEXT audio_path
    TEXT audio_deleted_at
    TEXT started_at
    TEXT ended_at
  }
  voice_transcripts {
    TEXT id PK
    TEXT session_id FK
    TEXT transcript_text
    TEXT edited_text
    TEXT language
  }
  voice_parsed_records {
    TEXT id PK
    TEXT session_id FK
    TEXT intent
    INTEGER schema_version
    TEXT parsed_json
    TEXT missing_fields_json
    REAL confidence
    TEXT validation_status
    TEXT confirmation_status
    TEXT target_table
    TEXT resolved_at
  }
  voice_confirmation_logs {
    TEXT id PK
    TEXT parsed_record_id FK
    TEXT action
    TEXT original_data
    TEXT modified_data
  }
  provider_preferences {
    TEXT provider_name PK
    TEXT capability
    INTEGER enabled
    TEXT settings_json
  }
```

### 3.8 舊資料匯入

```mermaid
erDiagram
  import_batches ||--o{ import_id_map : "batch_id"
  import_batches {
    TEXT id PK
    TEXT athlete_id FK
    TEXT file_type
    TEXT file_name
    INTEGER added_count
    INTEGER skipped_count
    INTEGER conflict_count
  }
  import_id_map {
    TEXT legacy_id PK
    TEXT target_table PK
    TEXT target_id PK
    TEXT batch_id FK
  }
```
