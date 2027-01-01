<!-- 由 scripts/gen_data_docs.py 產生，請勿直接編輯 -->
# 09 資料字典

- 階段：Phase 2 系統設計 · 狀態：已確認（2027-01-01）
- 由 `schema/` 產生。修改資料結構後執行 `python scripts/gen_data_docs.py`

## 共通規則

| 項目 | 規則 |
|---|---|
| ID | UUID 文字，由手機產生。參考資料用固定代碼 |
| 日期 | `YYYY-MM-DD`，當地日期 |
| 時間 | ISO 8601 UTC，例如 `2026-12-31T04:30:00Z` |
| 是非 | 0 = 否，1 = 是 |
| 沒有值 | NULL，不用 0 或空字串 |
| 必填 | 指資料庫不允許空白。表單的必填規則在 `schema/fields/`，可能更嚴格 |

## 選手

### `athletes` 選手檔案

| 欄位 | 說明 | 型別 | 單位 | 必填 | 限制與備註 |
|---|---|---|---|---|---|
| `id` | 識別碼（UUID，由手機產生） | TEXT |  | 是 | 主鍵 |
| `name` | 名稱 | TEXT |  | 是 |  |
| `sex` | 性別：M 男、F 女 | TEXT |  |  | `M`、`F` |
| `birth_year` | 出生年 | INTEGER |  |  |  |
| `height_cm` | 身高 | REAL | cm |  | 大於 0 |
| `division` | 參賽組別 | TEXT |  |  |  |
| `prep_phase` | 目前階段：非賽季、備賽、比賽週、恢復 | TEXT |  | 是 | `offseason`、`prep`、`peak_week`、`recovery`；預設 `offseason` |
| `prep_start_date` | 備賽開始日 | TEXT | 日期 |  |  |
| `activity_factor` | 活動係數 | REAL |  |  |  |
| `target_stage_weight_kg` | 目標上台體重 | REAL | kg |  |  |
| `weight_class_cap_kg` | 量級上限 | REAL | kg |  |  |
| `created_at` | 建立時間 | TEXT | UTC 時間 | 是 |  |
| `updated_at` | 最後修改時間 | TEXT | UTC 時間 | 是 |  |

## 訓練

### `workout_sessions` 一次訓練

| 欄位 | 說明 | 型別 | 單位 | 必填 | 限制與備註 |
|---|---|---|---|---|---|
| `id` | 識別碼（UUID，由手機產生） | TEXT |  | 是 | 主鍵 |
| `athlete_id` | 選手 | TEXT |  | 是 | → `athletes`，一起刪除 |
| `session_date` | 日期 | TEXT | 日期 | 是 |  |
| `label` | 課表名稱 | TEXT |  |  | 推、拉、腿 |
| `duration_min` | 訓練時間 | INTEGER | 分鐘 |  | 至少 0 |
| `overall_rpe` | 整體 RPE | REAL |  |  | 1–10 |
| `notes` | 備註 | TEXT |  |  |  |
| `created_at` | 建立時間 | TEXT | UTC 時間 | 是 |  |
| `updated_at` | 最後修改時間 | TEXT | UTC 時間 | 是 |  |

### `exercise_entries` 一個動作的紀錄

| 欄位 | 說明 | 型別 | 單位 | 必填 | 限制與備註 |
|---|---|---|---|---|---|
| `id` | 識別碼（UUID，由手機產生） | TEXT |  | 是 | 主鍵 |
| `session_id` | 訓練 | TEXT |  | 是 | → `workout_sessions`，一起刪除 |
| `exercise_id` | 動作名稱 | TEXT |  | 是 | → `exercises` |
| `position` | 當次訓練中的順序 | INTEGER |  | 是 | 預設 `1` |
| `rir` | RIR | INTEGER |  |  | 0–10；每個動作一個，不分組 |
| `is_key_lift` | 是否為關鍵動作 | INTEGER |  | 是 | `0`、`1`；預設 `0`；用來追蹤力量趨勢 |
| `is_planned` | 是否為計畫中的動作 | INTEGER |  | 是 | `0`、`1`；預設 `0` |
| `is_completed` | 是否完成 | INTEGER |  | 是 | `0`、`1`；預設 `1` |
| `notes` | 備註 | TEXT |  |  |  |
| `created_at` | 建立時間 | TEXT | UTC 時間 | 是 |  |
| `updated_at` | 最後修改時間 | TEXT | UTC 時間 | 是 |  |

### `exercise_sets` 每一組

不可重複：`entry_id` + `set_number`

| 欄位 | 說明 | 型別 | 單位 | 必填 | 限制與備註 |
|---|---|---|---|---|---|
| `id` | 識別碼（UUID，由手機產生） | TEXT |  | 是 | 主鍵 |
| `entry_id` | 動作紀錄 | TEXT |  | 是 | → `exercise_entries`，一起刪除 |
| `set_number` | 第幾組 | INTEGER |  | 是 | 至少 1 |
| `weight_kg` | 重量 | REAL | kg |  | 0–1000；徒手為 0；舊資料沒填為 NULL |
| `reps` | 次數 | INTEGER |  |  | 至少 0 |

### `exercises` 動作清單

不可重複：`name_en`

| 欄位 | 說明 | 型別 | 單位 | 必填 | 限制與備註 |
|---|---|---|---|---|---|
| `id` | 識別碼（UUID，由手機產生） | TEXT |  | 是 | 主鍵 |
| `name_en` | 英文名稱 | TEXT |  | 是 |  |
| `name_zh` | 中文名稱 | TEXT |  | 是 |  |
| `muscle_group_code` | 主要肌群代碼 | TEXT |  | 是 | → `muscle_groups` |
| `detail_tag` | 細項標籤 | TEXT |  |  | 上胸、背闊肌等細項，只當標籤 |
| `is_custom` | 是否為使用者自訂 | INTEGER |  | 是 | `0`、`1`；預設 `0` |

### `exercise_secondary_muscles` 動作的次要肌群

| 欄位 | 說明 | 型別 | 單位 | 必填 | 限制與備註 |
|---|---|---|---|---|---|
| `exercise_id` | 動作 | TEXT |  | 是 | 主鍵；→ `exercises`，一起刪除 |
| `muscle_group_code` | 次要肌群代碼 | TEXT |  | 是 | 主鍵；→ `muscle_groups` |

### `muscle_groups` 肌群（10 類）

不可重複：`name_zh`

| 欄位 | 說明 | 型別 | 單位 | 必填 | 限制與備註 |
|---|---|---|---|---|---|
| `code` | 代碼 | TEXT |  | 是 | 主鍵 |
| `name_zh` | 中文名稱 | TEXT |  | 是 |  |
| `sort_order` | 顯示順序 | INTEGER |  | 是 |  |

## 身體

### `body_compositions` 體組成

不可重複：`athlete_id` + `record_date` + `source`

| 欄位 | 說明 | 型別 | 單位 | 必填 | 限制與備註 |
|---|---|---|---|---|---|
| `id` | 識別碼（UUID，由手機產生） | TEXT |  | 是 | 主鍵 |
| `athlete_id` | 選手 | TEXT |  | 是 | → `athletes`，一起刪除 |
| `record_date` | 日期 | TEXT | 日期 | 是 |  |
| `source` | 資料來源 | TEXT |  | 是 | `inbody`、`manual`、`legacy_import`；預設 `inbody` |
| `weight_kg` | 體重 | REAL | kg |  | 大於 0 |
| `body_fat_pct` | 體脂率 | REAL | % |  | 0–100 |
| `skeletal_muscle_kg` | 骨骼肌 | REAL | kg |  | 大於 0 |
| `visceral_fat_level` | 內臟脂肪等級 | INTEGER |  |  |  |
| `body_water_pct` | 體水分 | REAL | % |  | 0–100 |
| `created_at` | 建立時間 | TEXT | UTC 時間 | 是 |  |
| `updated_at` | 最後修改時間 | TEXT | UTC 時間 | 是 |  |

### `body_measurements` 圍度

不可重複：`athlete_id` + `record_date`

| 欄位 | 說明 | 型別 | 單位 | 必填 | 限制與備註 |
|---|---|---|---|---|---|
| `id` | 識別碼（UUID，由手機產生） | TEXT |  | 是 | 主鍵 |
| `athlete_id` | 選手 | TEXT |  | 是 | → `athletes`，一起刪除 |
| `record_date` | 日期 | TEXT | 日期 | 是 |  |
| `neck_cm` | 頸圍 | REAL | cm |  |  |
| `shoulder_cm` | 肩圍 | REAL | cm |  |  |
| `chest_cm` | 胸圍 | REAL | cm |  |  |
| `waist_cm` | 腰圍 | REAL | cm |  |  |
| `hip_cm` | 臀圍 | REAL | cm |  |  |
| `upper_arm_left_cm` | 左上臂圍 | REAL | cm |  |  |
| `upper_arm_right_cm` | 右上臂圍 | REAL | cm |  |  |
| `forearm_cm` | 前臂圍 | REAL | cm |  |  |
| `thigh_left_cm` | 左大腿圍 | REAL | cm |  |  |
| `thigh_right_cm` | 右大腿圍 | REAL | cm |  |  |
| `calf_left_cm` | 左小腿圍 | REAL | cm |  |  |
| `calf_right_cm` | 右小腿圍 | REAL | cm |  |  |
| `wrist_cm` | 手腕圍 | REAL | cm |  |  |
| `created_at` | 建立時間 | TEXT | UTC 時間 | 是 |  |
| `updated_at` | 最後修改時間 | TEXT | UTC 時間 | 是 |  |

### `skinfold_records` 7 點皮脂

不可重複：`athlete_id` + `record_date`

| 欄位 | 說明 | 型別 | 單位 | 必填 | 限制與備註 |
|---|---|---|---|---|---|
| `id` | 識別碼（UUID，由手機產生） | TEXT |  | 是 | 主鍵 |
| `athlete_id` | 選手 | TEXT |  | 是 | → `athletes`，一起刪除 |
| `record_date` | 日期 | TEXT | 日期 | 是 |  |
| `chest_mm` | 胸皮脂 | REAL | mm |  |  |
| `midaxillary_mm` | 腋中皮脂 | REAL | mm |  |  |
| `triceps_mm` | 三頭皮脂 | REAL | mm |  |  |
| `subscapular_mm` | 肩胛下皮脂 | REAL | mm |  |  |
| `abdomen_mm` | 腹部皮脂 | REAL | mm |  |  |
| `suprailiac_mm` | 髂上皮脂 | REAL | mm |  |  |
| `thigh_mm` | 大腿皮脂 | REAL | mm |  |  |
| `created_at` | 建立時間 | TEXT | UTC 時間 | 是 |  |
| `updated_at` | 最後修改時間 | TEXT | UTC 時間 | 是 |  |

## 恢復與健康

### `daily_checkins` 每日狀態

不可重複：`athlete_id` + `checkin_date`

| 欄位 | 說明 | 型別 | 單位 | 必填 | 限制與備註 |
|---|---|---|---|---|---|
| `id` | 識別碼（UUID，由手機產生） | TEXT |  | 是 | 主鍵 |
| `athlete_id` | 選手 | TEXT |  | 是 | → `athletes`，一起刪除 |
| `checkin_date` | 日期 | TEXT | 日期 | 是 |  |
| `weight_kg` | 晨起體重 | REAL | kg |  | 大於 0 |
| `watch_sleep_score` | 手錶睡眠分數 | REAL |  |  | 0–100；沒測到為 NULL，不可填 0 |
| `watch_model` | 手錶型號 | TEXT |  |  |  |
| `sleep_self` | 睡眠自評 | INTEGER |  |  | 1–5 |
| `sleep_hours` | 睡眠時數 | REAL | 小時 |  | 0–24 |
| `bed_time` | 上床時間 | TEXT |  |  | YYYY-MM-DDTHH:MM，當地時間 |
| `wake_time` | 起床時間 | TEXT |  |  |  |
| `daytime_alertness` | 白天精神 | INTEGER |  |  | 1–5 |
| `sleep_score` | 睡眠分數（計算結果） | REAL |  |  | 1–5 |
| `sleep_source` | 睡眠分數來源 | TEXT |  |  | `watch`、`self_full`、`self_basic`、`legacy_self` |
| `stress` | 壓力 | INTEGER |  |  | 1–5；5 = 壓力最大 |
| `legacy_stress_10` | 舊系統壓力原始值 | INTEGER |  |  | 1–10；舊系統原始值 |
| `self_recovery` | 自覺恢復 | INTEGER |  |  | 1–5 |
| `hunger` | 飢餓 | INTEGER |  |  | 1–5；5 = 最餓 |
| `energy` | 精力 | INTEGER |  |  | 1–5 |
| `mood` | 心情 | INTEGER |  |  | 1–5 |
| `digestion` | 腸胃 | INTEGER |  |  | 1–5 |
| `diet_score` | 飲食執行 | INTEGER |  |  | 1–5 |
| `training_score` | 訓練品質 | INTEGER |  |  | 1–5 |
| `bloating` | 脹氣 | INTEGER |  |  | `0`、`1` |
| `water_manipulation` | 排水介入 | INTEGER |  | 是 | `0`、`1`；預設 `0` |
| `notes` | 備註 | TEXT |  |  |  |
| `created_at` | 建立時間 | TEXT | UTC 時間 | 是 |  |
| `updated_at` | 最後修改時間 | TEXT | UTC 時間 | 是 |  |

### `daily_symptoms` 當日症狀

| 欄位 | 說明 | 型別 | 單位 | 必填 | 限制與備註 |
|---|---|---|---|---|---|
| `checkin_id` | 每日狀態 | TEXT |  | 是 | 主鍵；→ `daily_checkins`，一起刪除 |
| `symptom_code` | 症狀 | TEXT |  | 是 | 主鍵 |

### `recovery_metrics` 進階恢復數據

不可重複：`athlete_id` + `record_date`

| 欄位 | 說明 | 型別 | 單位 | 必填 | 限制與備註 |
|---|---|---|---|---|---|
| `id` | 識別碼（UUID，由手機產生） | TEXT |  | 是 | 主鍵 |
| `athlete_id` | 選手 | TEXT |  | 是 | → `athletes`，一起刪除 |
| `record_date` | 日期 | TEXT | 日期 | 是 |  |
| `resting_hr_bpm` | 安靜心率 | INTEGER | 次/分 |  |  |
| `hrv_ms` | 心率變異 | REAL | ms |  |  |
| `soreness` | 痠痛程度 | INTEGER |  |  | 1–10 |
| `steps` | 步數 | INTEGER |  |  |  |
| `cardio_min` | 有氧時間 | INTEGER | 分鐘 |  |  |
| `created_at` | 建立時間 | TEXT | UTC 時間 | 是 |  |
| `updated_at` | 最後修改時間 | TEXT | UTC 時間 | 是 |  |

### `vital_records` 血壓與血氧

| 欄位 | 說明 | 型別 | 單位 | 必填 | 限制與備註 |
|---|---|---|---|---|---|
| `id` | 識別碼（UUID，由手機產生） | TEXT |  | 是 | 主鍵 |
| `athlete_id` | 選手 | TEXT |  | 是 | → `athletes`，一起刪除 |
| `record_date` | 日期 | TEXT | 日期 | 是 |  |
| `record_time` | 測量時間 | TEXT |  |  | HH:MM，舊資料沒有時間 |
| `measurement_phase` | 運動前或運動後 | TEXT |  | 是 | `pre_activity`、`post_activity` |
| `activity_note` | 活動說明 | TEXT |  |  |  |
| `systolic_mmhg` | 收縮壓 | INTEGER | mmHg |  |  |
| `diastolic_mmhg` | 舒張壓 | INTEGER | mmHg |  |  |
| `spo2_pct` | 血氧 | REAL | % |  | 0–100 |
| `perfusion_index` | 灌流指數 | REAL |  |  |  |
| `created_at` | 建立時間 | TEXT | UTC 時間 | 是 |  |
| `updated_at` | 最後修改時間 | TEXT | UTC 時間 | 是 |  |

### `water_response_records` 排水反應

不可重複：`athlete_id` + `start_date`

| 欄位 | 說明 | 型別 | 單位 | 必填 | 限制與備註 |
|---|---|---|---|---|---|
| `id` | 識別碼（UUID，由手機產生） | TEXT |  | 是 | 主鍵 |
| `athlete_id` | 選手 | TEXT |  | 是 | → `athletes`，一起刪除 |
| `start_date` | 開始日期 | TEXT | 日期 | 是 |  |
| `start_weight_kg` | 開始體重 | REAL | kg | 是 | 大於 0 |
| `next_day_weight_kg` | 隔日體重 | REAL | kg |  | 大於 0 |
| `body_response` | 身體反應 | TEXT |  |  |  |
| `created_at` | 建立時間 | TEXT | UTC 時間 | 是 |  |
| `updated_at` | 最後修改時間 | TEXT | UTC 時間 | 是 |  |

## 飲食

### `meals` 一餐

| 欄位 | 說明 | 型別 | 單位 | 必填 | 限制與備註 |
|---|---|---|---|---|---|
| `id` | 識別碼（UUID，由手機產生） | TEXT |  | 是 | 主鍵 |
| `athlete_id` | 選手 | TEXT |  | 是 | → `athletes`，一起刪除 |
| `meal_date` | 日期 | TEXT | 日期 | 是 |  |
| `meal_type` | 餐次 | TEXT |  | 是 | `breakfast`、`lunch`、`dinner`、`snack` |
| `notes` | 備註 | TEXT |  |  |  |
| `created_at` | 建立時間 | TEXT | UTC 時間 | 是 |  |
| `updated_at` | 最後修改時間 | TEXT | UTC 時間 | 是 |  |

### `meal_items` 一餐中的食物

| 欄位 | 說明 | 型別 | 單位 | 必填 | 限制與備註 |
|---|---|---|---|---|---|
| `id` | 識別碼（UUID，由手機產生） | TEXT |  | 是 | 主鍵 |
| `meal_id` | 餐次 | TEXT |  | 是 | → `meals`，一起刪除 |
| `food_id` | 食物 | TEXT |  |  | → `foods`，刪除時清空 |
| `food_name` | 食物名稱（當時） | TEXT |  | 是 |  |
| `grams` | 份量 | REAL |  | 是 | 大於 0 |
| `kcal` | 熱量 | REAL | kcal |  |  |
| `protein_g` | 蛋白質 | REAL | g |  |  |
| `carb_g` | 碳水化合物 | REAL | g |  |  |
| `fat_g` | 脂肪 | REAL | g |  |  |
| `fiber_g` | 膳食纖維 | REAL | g |  |  |
| `sodium_mg` | 鈉 | REAL | mg |  |  |

### `foods` 食物資料庫

不可重複：`source` + `source_code`

| 欄位 | 說明 | 型別 | 單位 | 必填 | 限制與備註 |
|---|---|---|---|---|---|
| `id` | 識別碼（UUID，由手機產生） | TEXT |  | 是 | 主鍵 |
| `source` | 資料來源 | TEXT |  | 是 | `tfda`、`custom` |
| `source_code` | 來源編號 | TEXT |  |  | 食藥署整合編號；自訂食物為 NULL |
| `owner_athlete_id` | 自訂食物的擁有者 | TEXT |  |  | → `athletes`，一起刪除；只有自訂食物才有 |
| `name_zh` | 中文名稱 | TEXT |  | 是 |  |
| `alias` | 俗名 | TEXT |  |  |  |
| `kcal_per_100g` | 每 100 克熱量 | REAL | kcal |  |  |
| `protein_per_100g` | 每 100 克蛋白質 | REAL | g |  |  |
| `carb_per_100g` | 每 100 克碳水化合物 | REAL | g |  |  |
| `fat_per_100g` | 每 100 克脂肪 | REAL | g |  |  |
| `fiber_per_100g` | 每 100 克膳食纖維 | REAL | g |  |  |
| `sodium_mg_per_100g` | 每 100 克鈉 | REAL | mg |  |  |

### `food_portions` 自訂份量

不可重複：`athlete_id` + `food_id` + `label`

| 欄位 | 說明 | 型別 | 單位 | 必填 | 限制與備註 |
|---|---|---|---|---|---|
| `id` | 識別碼（UUID，由手機產生） | TEXT |  | 是 | 主鍵 |
| `athlete_id` | 選手 | TEXT |  | 是 | → `athletes`，一起刪除 |
| `food_id` | 食物 | TEXT |  | 是 | → `foods`，一起刪除 |
| `label` | 份量名稱，例如「碗」 | TEXT |  | 是 |  |
| `grams` | 克數 | REAL |  | 是 | 大於 0 |

### `daily_nutrition_totals` 每日營養總量與飲水

不可重複：`athlete_id` + `record_date`

| 欄位 | 說明 | 型別 | 單位 | 必填 | 限制與備註 |
|---|---|---|---|---|---|
| `id` | 識別碼（UUID，由手機產生） | TEXT |  | 是 | 主鍵 |
| `athlete_id` | 選手 | TEXT |  | 是 | → `athletes`，一起刪除 |
| `record_date` | 日期 | TEXT | 日期 | 是 |  |
| `kcal` | 熱量 | REAL | kcal |  |  |
| `protein_g` | 蛋白質 | REAL | g |  |  |
| `carb_g` | 碳水化合物 | REAL | g |  |  |
| `fat_g` | 脂肪 | REAL | g |  |  |
| `fiber_g` | 膳食纖維 | REAL | g |  |  |
| `water_ml` | 飲水量 | REAL | ml |  |  |
| `sodium_mg` | 鈉 | REAL | mg |  |  |
| `day_type` | 當日類型：一般、refeed、diet break | TEXT |  | 是 | `normal`、`refeed`、`diet_break`；預設 `normal`；解讀體重時要納入 |
| `created_at` | 建立時間 | TEXT | UTC 時間 | 是 |  |
| `updated_at` | 最後修改時間 | TEXT | UTC 時間 | 是 |  |

### `nutrition_targets` 營養目標

不可重複：`athlete_id` + `effective_from` + `applies_to`

| 欄位 | 說明 | 型別 | 單位 | 必填 | 限制與備註 |
|---|---|---|---|---|---|
| `id` | 識別碼（UUID，由手機產生） | TEXT |  | 是 | 主鍵 |
| `athlete_id` | 選手 | TEXT |  | 是 | → `athletes`，一起刪除 |
| `effective_from` | 生效日 | TEXT |  | 是 |  |
| `applies_to` | 適用的日子 | TEXT |  | 是 | `all`、`training`、`rest`、`refeed`、`diet_break`；預設 `all` |
| `kcal` | 熱量 | REAL | kcal |  |  |
| `protein_g` | 蛋白質 | REAL | g |  |  |
| `carb_g` | 碳水化合物 | REAL | g |  |  |
| `fat_g` | 脂肪 | REAL | g |  |  |

## Posing、比賽與每週 Check-in

### `poses` 姿勢清單

| 欄位 | 說明 | 型別 | 單位 | 必填 | 限制與備註 |
|---|---|---|---|---|---|
| `code` | 代碼 | TEXT |  | 是 | 主鍵 |
| `name_en` | 英文名稱 | TEXT |  | 是 |  |
| `sort_order` | 顯示順序 | INTEGER |  | 是 |  |

### `posing_practices` Posing 練習

| 欄位 | 說明 | 型別 | 單位 | 必填 | 限制與備註 |
|---|---|---|---|---|---|
| `id` | 識別碼（UUID，由手機產生） | TEXT |  | 是 | 主鍵 |
| `athlete_id` | 選手 | TEXT |  | 是 | → `athletes`，一起刪除 |
| `practice_date` | 日期 | TEXT | 日期 | 是 |  |
| `pose_code` | 姿勢 | TEXT |  | 是 | → `poses` |
| `duration_min` | 練習時間 | REAL | 分鐘 |  | 至少 0 |
| `recording_count` | 錄影次數 | INTEGER |  |  | 至少 0 |
| `notes` | 備註 | TEXT |  |  | 主觀紀錄，不能取代影片分析 |
| `created_at` | 建立時間 | TEXT | UTC 時間 | 是 |  |
| `updated_at` | 最後修改時間 | TEXT | UTC 時間 | 是 |  |

### `competitions` 比賽

| 欄位 | 說明 | 型別 | 單位 | 必填 | 限制與備註 |
|---|---|---|---|---|---|
| `id` | 識別碼（UUID，由手機產生） | TEXT |  | 是 | 主鍵 |
| `athlete_id` | 選手 | TEXT |  | 是 | → `athletes`，一起刪除 |
| `name` | 名稱 | TEXT |  |  |  |
| `event_date` | 比賽日期 | TEXT | 日期 | 是 |  |
| `division` | 參賽組別 | TEXT |  |  |  |
| `created_at` | 建立時間 | TEXT | UTC 時間 | 是 |  |
| `updated_at` | 最後修改時間 | TEXT | UTC 時間 | 是 |  |

### `weekly_checkins` 每週 Check-in

不可重複：`athlete_id` + `week_of`

| 欄位 | 說明 | 型別 | 單位 | 必填 | 限制與備註 |
|---|---|---|---|---|---|
| `id` | 識別碼（UUID，由手機產生） | TEXT |  | 是 | 主鍵 |
| `athlete_id` | 選手 | TEXT |  | 是 | → `athletes`，一起刪除 |
| `week_of` | 該週週一 | TEXT |  | 是 | 該週週一 |
| `checkin_date` | Check-in 日期 | TEXT | 日期 | 是 |  |
| `conditioning_score` | 線條與乾度評分 | INTEGER |  |  | 1–5 |
| `fullness_score` | 飽滿度評分 | INTEGER |  |  | 1–5 |
| `symmetry_score` | 對稱評分 | INTEGER |  |  | 1–5 |
| `photo_trend` | 與上週照片相比 | TEXT |  |  | `improved`、`same`、`worse`；與上週照片相比，由人判斷 |
| `scored_by` | 評分者：自己或教練 | TEXT |  |  | `self`、`coach` |
| `lagging_areas_json` | 落後部位清單 | TEXT |  | 是 | 預設 `[]` |
| `menstrual_status` | 月經狀態 | TEXT |  |  | 敏感資料，只在 sex = 'F' 顯示，選填 |
| `coach_notes` | 教練備註 | TEXT |  |  |  |
| `created_at` | 建立時間 | TEXT | UTC 時間 | 是 |  |
| `updated_at` | 最後修改時間 | TEXT | UTC 時間 | 是 |  |

### `checkin_photos` 體態照片

| 欄位 | 說明 | 型別 | 單位 | 必填 | 限制與備註 |
|---|---|---|---|---|---|
| `id` | 識別碼（UUID，由手機產生） | TEXT |  | 是 | 主鍵 |
| `weekly_checkin_id` | 每週 Check-in | TEXT |  | 是 | → `weekly_checkins`，一起刪除 |
| `pose_code` | 姿勢代碼 | TEXT |  | 是 | → `poses` |
| `file_path` | 照片在 App 私有目錄的路徑 | TEXT |  | 是 |  |
| `created_at` | 建立時間 | TEXT | UTC 時間 | 是 |  |

### `prep_suggestions` 備賽建議

| 欄位 | 說明 | 型別 | 單位 | 必填 | 限制與備註 |
|---|---|---|---|---|---|
| `id` | 識別碼（UUID，由手機產生） | TEXT |  | 是 | 主鍵 |
| `athlete_id` | 選手 | TEXT |  | 是 | → `athletes`，一起刪除 |
| `week_of` | 該週週一 | TEXT |  | 是 |  |
| `rule_id` | 規則編號 | INTEGER |  | 是 |  |
| `rules_version` | 規則版本 | TEXT |  | 是 |  |
| `metrics_json` | 判斷時的數據 | TEXT |  | 是 |  |
| `suggestion` | 建議內容 | TEXT |  | 是 |  |
| `needs_coach_review` | 是否需教練確認 | INTEGER |  | 是 | `0`、`1`；預設 `1` |
| `safety_alert` | 是否為安全提醒 | INTEGER |  | 是 | `0`、`1`；預設 `0` |
| `decision` | 使用者的決定 | TEXT |  |  | `accepted`、`rejected`、`deferred` |
| `created_at` | 建立時間 | TEXT | UTC 時間 | 是 |  |

## 備忘錄與提醒

### `memos` 備忘錄

| 欄位 | 說明 | 型別 | 單位 | 必填 | 限制與備註 |
|---|---|---|---|---|---|
| `id` | 識別碼（UUID，由手機產生） | TEXT |  | 是 | 主鍵 |
| `athlete_id` | 選手 | TEXT |  | 是 | → `athletes`，一起刪除 |
| `memo_date` | 日期 | TEXT | 日期 | 是 | 預設輸入當天，可修改 |
| `body` | 內容 | TEXT |  | 是 | 不可空白 |
| `source` | 來源 | TEXT |  | 是 | `coach`、`self`、`other`；預設 `coach` |
| `category` | 分類 | TEXT |  | 是 | `training`、`nutrition`、`posing`、`recovery`、`concept`、`general`；預設 `general` |
| `input_mode` | 輸入方式 | TEXT |  | 是 | `manual`、`voice`、`shared_text` |
| `is_pinned` | 是否置頂 | INTEGER |  | 是 | `0`、`1`；預設 `0` |
| `created_at` | 建立時間 | TEXT | UTC 時間 | 是 |  |
| `updated_at` | 最後修改時間 | TEXT | UTC 時間 | 是 |  |

### `reminder_settings` 提醒項目設定

| 欄位 | 說明 | 型別 | 單位 | 必填 | 限制與備註 |
|---|---|---|---|---|---|
| `athlete_id` | 選手 | TEXT |  | 是 | 主鍵；→ `athletes`，一起刪除 |
| `item_code` | 提醒項目代碼 | TEXT |  | 是 | 主鍵 |
| `enabled` | 是否啟用 | INTEGER |  | 是 | `0`、`1`；預設 `1` |
| `weekdays` | 適用星期 | TEXT |  | 是 | 預設 `1,2,3,4,5,6,7`；1 = 週一；訓練日、每週 Check-in 的星期 |

### `reminder_times` 通知時間

| 欄位 | 說明 | 型別 | 單位 | 必填 | 限制與備註 |
|---|---|---|---|---|---|
| `athlete_id` | 選手 | TEXT |  | 是 | 主鍵；→ `athletes`，一起刪除 |
| `slot` | 早上或晚上 | TEXT |  | 是 | 主鍵；`morning`、`evening` |
| `notify_at` | 通知時間 | TEXT | UTC 時間 | 是 | HH:MM，當地時間 |
| `enabled` | 是否啟用 | INTEGER |  | 是 | `0`、`1`；預設 `1` |

### `reminder_skips` 今天跳過

| 欄位 | 說明 | 型別 | 單位 | 必填 | 限制與備註 |
|---|---|---|---|---|---|
| `athlete_id` | 選手 | TEXT |  | 是 | 主鍵；→ `athletes`，一起刪除 |
| `skip_date` | 跳過的日期 | TEXT | 日期 | 是 | 主鍵 |
| `item_code` | 提醒項目代碼 | TEXT |  | 是 | 主鍵 |
| `created_at` | 建立時間 | TEXT | UTC 時間 | 是 |  |

## 語音

### `voice_sessions` 一次語音或分享

| 欄位 | 說明 | 型別 | 單位 | 必填 | 限制與備註 |
|---|---|---|---|---|---|
| `id` | 識別碼（UUID，由手機產生） | TEXT |  | 是 | 主鍵 |
| `athlete_id` | 選手 | TEXT |  | 是 | → `athletes`，一起刪除 |
| `input_mode` | 輸入方式 | TEXT |  | 是 | `after_recording`、`shared_text`、`clipboard` |
| `transcription_provider` | 轉錄服務 | TEXT |  |  | 分享文字時為 NULL |
| `parsing_provider` | 解析服務 | TEXT |  |  |  |
| `status` | 處理狀態 | TEXT |  | 是 | `recorded`、`transcribing`、`transcribed`、`parsing`、`awaiting_confirmation`、`completed`、`cancelled`、`failed` |
| `audio_path` | 暫存音檔路徑 | TEXT |  |  | 轉錄後刪檔並清成 NULL |
| `audio_deleted_at` | 音檔刪除時間 | TEXT | UTC 時間 |  |  |
| `started_at` | 開始時間 | TEXT | UTC 時間 | 是 |  |
| `ended_at` | 結束時間 | TEXT | UTC 時間 |  |  |

### `voice_transcripts` 轉錄文字

| 欄位 | 說明 | 型別 | 單位 | 必填 | 限制與備註 |
|---|---|---|---|---|---|
| `id` | 識別碼（UUID，由手機產生） | TEXT |  | 是 | 主鍵 |
| `session_id` | 語音紀錄 | TEXT |  | 是 | → `voice_sessions`，一起刪除 |
| `transcript_text` | 轉錄原文 | TEXT |  | 是 |  |
| `edited_text` | 使用者修改後的文字 | TEXT |  |  |  |
| `language` | 語言代碼 | TEXT |  |  |  |
| `created_at` | 建立時間 | TEXT | UTC 時間 | 是 |  |

### `voice_parsed_records` 待確認紀錄

| 欄位 | 說明 | 型別 | 單位 | 必填 | 限制與備註 |
|---|---|---|---|---|---|
| `id` | 識別碼（UUID，由手機產生） | TEXT |  | 是 | 主鍵 |
| `session_id` | 語音紀錄 | TEXT |  | 是 | → `voice_sessions`，一起刪除 |
| `intent` | 意圖 | TEXT |  | 是 |  |
| `schema_version` | 欄位 Schema 版本 | INTEGER |  | 是 |  |
| `parsed_json` | 目前的欄位內容 | TEXT |  | 是 |  |
| `missing_fields_json` | 缺少的必填欄位 | TEXT |  | 是 | 預設 `[]` |
| `confidence` | 信心值；第一版留空 | REAL |  |  | 0–1 |
| `validation_status` | 驗證結果 | TEXT |  | 是 | `valid`、`incomplete`、`invalid` |
| `confirmation_status` | 確認狀態 | TEXT |  | 是 | `pending`、`confirmed`、`cancelled`；預設 `pending` |
| `target_table` | 寫入的資料表 | TEXT |  |  |  |
| `created_at` | 建立時間 | TEXT | UTC 時間 | 是 |  |
| `resolved_at` | 確認或取消的時間 | TEXT | UTC 時間 |  |  |

### `voice_confirmation_logs` 確認與修改歷史

| 欄位 | 說明 | 型別 | 單位 | 必填 | 限制與備註 |
|---|---|---|---|---|---|
| `id` | 識別碼（UUID，由手機產生） | TEXT |  | 是 | 主鍵 |
| `parsed_record_id` | 待確認紀錄 | TEXT |  | 是 | → `voice_parsed_records`，一起刪除 |
| `action` | 使用者的動作 | TEXT |  | 是 | `confirm`、`edit`、`correct`、`delete`、`cancel`、`keep_both`、`replace` |
| `original_data` | 修改前內容 | TEXT |  |  |  |
| `modified_data` | 修改後內容 | TEXT |  |  |  |
| `created_at` | 建立時間 | TEXT | UTC 時間 | 是 |  |

### `provider_preferences` AI 服務偏好

| 欄位 | 說明 | 型別 | 單位 | 必填 | 限制與備註 |
|---|---|---|---|---|---|
| `provider_name` | 服務代碼 | TEXT |  | 是 | 主鍵 |
| `capability` | 用途 | TEXT |  | 是 | `transcription`、`parsing`、`both`、`text_import` |
| `enabled` | 是否啟用 | INTEGER |  | 是 | `0`、`1`；預設 `1` |
| `settings_json` | 其他設定，包含同意上傳的時間與說明版本；不含金鑰 | TEXT |  |  |  |

## 舊資料匯入

### `import_batches` 匯入批次

| 欄位 | 說明 | 型別 | 單位 | 必填 | 限制與備註 |
|---|---|---|---|---|---|
| `id` | 識別碼（UUID，由手機產生） | TEXT |  | 是 | 主鍵 |
| `athlete_id` | 選手 | TEXT |  | 是 | → `athletes`，一起刪除 |
| `file_type` | 檔案類型 | TEXT |  | 是 | `json_backup`、`excel_template`、`csv`、`inbody_csv` |
| `file_name` | 檔名 | TEXT |  |  |  |
| `added_count` | 新增筆數 | INTEGER |  | 是 | 預設 `0` |
| `skipped_count` | 略過筆數 | INTEGER |  | 是 | 預設 `0` |
| `conflict_count` | 衝突筆數 | INTEGER |  | 是 | 預設 `0` |
| `created_at` | 建立時間 | TEXT | UTC 時間 | 是 |  |

### `import_id_map` 新舊編號對照

| 欄位 | 說明 | 型別 | 單位 | 必填 | 限制與備註 |
|---|---|---|---|---|---|
| `legacy_id` | 舊系統編號 | TEXT |  | 是 | 主鍵 |
| `target_table` | 寫入的資料表 | TEXT |  | 是 | 主鍵 |
| `target_id` | 新系統編號 | TEXT |  | 是 | 主鍵 |
| `batch_id` | 匯入批次 | TEXT |  | 是 | → `import_batches`，一起刪除 |
