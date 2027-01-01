# 14 語音欄位對應

- 階段：Phase 2 系統設計 · 日期：2026-12-31 · 狀態：已確認（2027-01-01）
- 第 4 節由 `schema/fields/` 產生，修改後執行 `python scripts/gen_data_docs.py`

## 1. 對應規則

1. 先丟棄 Schema 沒有的欄位。
2. 轉換型別：「六十」由 AI 轉成 `60`，手機再檢查是不是數字。
3. 換算單位，見第 2 節。
4. 對應參考資料，見第 3 節。
5. 帶入預設值。只有日期、備忘來源與分類、手錶型號、排水介入有預設，而且要在畫面標示。
6. 檢查範圍與必填。每日狀態可以只填一部分。超出範圍時保留數值、標示錯誤，不自動修正。

## 2. 單位與日期

| 說法 | 結果 |
|---|---|
| 135 磅、135 lb | × 0.45359237 = 61.2 kg，並顯示原始說法 |
| 一公斤半 | 1.5 kg |
| 沒說單位 | 用欄位的標準單位，並標示「未說單位」 |
| 今天、昨天、前天 | 以手機當地日期換算 |
| 上週五 | 換算後標示日期，請使用者確認 |
| 下週開始 | 下週一，請使用者確認 |
| 半夜 12 點後說「今天」 | 用手機當下的日期，不猜測是前一天 |

手機把當地日期與時區一起送出，避免後端用錯時區。

## 3. 名稱對應

| 種類 | 順序 | 找不到時 |
|---|---|---|
| 動作 | 代碼 → 中英文名稱 → 相近名稱清單 | 使用者選擇或新增，不自動挑一個 |
| 姿勢 | 代碼 → 英文名稱 | 使用者選擇 |
| 食物 | 自訂食物 → 食藥署名稱 → 俗名 | 使用者選擇或新增自訂食物 |
| 份量 | 該食物的自訂份量 | 使用者輸入克數，並可存成自訂份量 |

有多個相近結果時，一律列出來讓使用者選。「臥推」可能是槓鈴、啞鈴或史密斯，不能直接當成槓鈴。

食物比對在手機上完成，後端不知道食物資料庫的內容。AI 只回傳使用者說的食物名稱。

## 4. 各意圖的欄位

<!-- BEGIN fields -->
### 單一動作紀錄（`exercise_record`）

可重複：`exercise.weight`、`exercise.reps`、`exercise.sets`，用 `group` 區分。

| 欄位代碼 | 名稱 | 型別 | 範圍 | 必填 | 寫入 |
|---|---|---|---|---|---|
| `exercise.date` | 日期 | 日期 |  | 是 | `workout_sessions.session_date` |
| `exercise.name` | 動作名稱 | 對應清單 |  | 是 | `exercise_entries.exercise_id` |
| `exercise.weight` | 重量 | 小數 | 0–1000 kg | 是 | `exercise_sets.weight_kg` |
| `exercise.reps` | 次數 | 整數 | 至少 0 | 是 | `exercise_sets.reps` |
| `exercise.sets` | 組數 | 整數 | 1–50 | 是 | 換算後不單獨儲存 |
| `exercise.rir` | RIR | 整數 | 0–10 |  | `exercise_entries.rir` |
| `exercise.notes` | 備註 | 文字 |  |  | `exercise_entries.notes` |

### 訓練紀錄（`workout_record`）

選填欄位至少要有 1 個，否則視為不完整。

| 欄位代碼 | 名稱 | 型別 | 範圍 | 必填 | 寫入 |
|---|---|---|---|---|---|
| `workout.date` | 日期 | 日期 |  | 是 | `workout_sessions.session_date` |
| `workout.label` | 課表名稱 | 文字 |  |  | `workout_sessions.label` |
| `workout.duration` | 訓練時間 | 整數 | 0–600 min |  | `workout_sessions.duration_min` |
| `workout.rpe` | 整體 RPE | 小數 | 1–10 |  | `workout_sessions.overall_rpe` |
| `workout.notes` | 備註 | 文字 |  |  | `workout_sessions.notes` |

### 體組成（`body_composition`）

選填欄位至少要有 1 個，否則視為不完整。

| 欄位代碼 | 名稱 | 型別 | 範圍 | 必填 | 寫入 |
|---|---|---|---|---|---|
| `composition.date` | 日期 | 日期 |  | 是 | `body_compositions.record_date` |
| `composition.weight` | 體重 | 小數 | 20–300 kg |  | `body_compositions.weight_kg` |
| `composition.body_fat` | 體脂率 | 小數 | 1–70 % |  | `body_compositions.body_fat_pct` |
| `composition.skeletal_muscle` | 骨骼肌 | 小數 | 5–100 kg |  | `body_compositions.skeletal_muscle_kg` |
| `composition.visceral_fat` | 內臟脂肪等級 | 整數 | 1–30 |  | `body_compositions.visceral_fat_level` |
| `composition.body_water` | 體水分 | 小數 | 20–80 % |  | `body_compositions.body_water_pct` |

### 身體測量（`body_measurement`）

選填欄位至少要有 1 個，否則視為不完整。

| 欄位代碼 | 名稱 | 型別 | 範圍 | 必填 | 寫入 |
|---|---|---|---|---|---|
| `measurement.date` | 日期 | 日期 |  | 是 | `body_measurements.record_date` |
| `measurement.neck` | 頸圍 | 小數 | 5–250 cm |  | `body_measurements.neck_cm` |
| `measurement.shoulder` | 肩圍 | 小數 | 5–250 cm |  | `body_measurements.shoulder_cm` |
| `measurement.chest` | 胸圍 | 小數 | 5–250 cm |  | `body_measurements.chest_cm` |
| `measurement.waist` | 腰圍 | 小數 | 5–250 cm |  | `body_measurements.waist_cm` |
| `measurement.hip` | 臀圍 | 小數 | 5–250 cm |  | `body_measurements.hip_cm` |
| `measurement.upper_arm_left` | 左上臂圍 | 小數 | 5–250 cm |  | `body_measurements.upper_arm_left_cm` |
| `measurement.upper_arm_right` | 右上臂圍 | 小數 | 5–250 cm |  | `body_measurements.upper_arm_right_cm` |
| `measurement.forearm` | 前臂圍 | 小數 | 5–250 cm |  | `body_measurements.forearm_cm` |
| `measurement.thigh_left` | 左大腿圍 | 小數 | 5–250 cm |  | `body_measurements.thigh_left_cm` |
| `measurement.thigh_right` | 右大腿圍 | 小數 | 5–250 cm |  | `body_measurements.thigh_right_cm` |
| `measurement.calf_left` | 左小腿圍 | 小數 | 5–250 cm |  | `body_measurements.calf_left_cm` |
| `measurement.calf_right` | 右小腿圍 | 小數 | 5–250 cm |  | `body_measurements.calf_right_cm` |
| `measurement.wrist` | 手腕圍 | 小數 | 5–250 cm |  | `body_measurements.wrist_cm` |

### 每日狀態（`daily_checkin`）

可以分次填寫。必填欄位沒填齊時仍可儲存，但標示未完成。

| 欄位代碼 | 名稱 | 型別 | 範圍 | 必填 | 寫入 |
|---|---|---|---|---|---|
| `checkin.date` | 日期 | 日期 |  | 是 | `daily_checkins.checkin_date` |
| `checkin.weight` | 晨起體重 | 小數 | 20–300 kg | 是 | `daily_checkins.weight_kg` |
| `checkin.watch_sleep_score` | 手錶睡眠分數 | 小數 | 0–100 score |  | `daily_checkins.watch_sleep_score` |
| `checkin.watch_model` | 手錶型號 | 文字 |  |  | `daily_checkins.watch_model` |
| `checkin.sleep_self` | 睡眠自評 | 整數 | 1–5 score | 沒有手錶分數時 | `daily_checkins.sleep_self` |
| `checkin.sleep_hours` | 睡眠時數 | 小數 | 0–24 h | 沒有手錶分數時 | `daily_checkins.sleep_hours` |
| `checkin.bed_time` | 上床時間 | 日期時間 |  |  | `daily_checkins.bed_time` |
| `checkin.wake_time` | 起床時間 | 日期時間 |  |  | `daily_checkins.wake_time` |
| `checkin.daytime_alertness` | 白天精神 | 整數 | 1–5 score |  | `daily_checkins.daytime_alertness` |
| `checkin.stress` | 壓力 | 整數 | 1–5 score | 是 | `daily_checkins.stress` |
| `checkin.self_recovery` | 自覺恢復 | 整數 | 1–5 score | 是 | `daily_checkins.self_recovery` |
| `checkin.hunger` | 飢餓 | 整數 | 1–5 score |  | `daily_checkins.hunger` |
| `checkin.energy` | 精力 | 整數 | 1–5 score |  | `daily_checkins.energy` |
| `checkin.mood` | 心情 | 整數 | 1–5 score |  | `daily_checkins.mood` |
| `checkin.digestion` | 腸胃 | 整數 | 1–5 score |  | `daily_checkins.digestion` |
| `checkin.diet_score` | 飲食執行 | 整數 | 1–5 score |  | `daily_checkins.diet_score` |
| `checkin.training_score` | 訓練品質 | 整數 | 1–5 score |  | `daily_checkins.training_score` |
| `checkin.bloating` | 脹氣 | 是非 |  |  | `daily_checkins.bloating` |
| `checkin.water_manipulation` | 排水介入 | 是非 |  |  | `daily_checkins.water_manipulation` |
| `checkin.symptoms` | 症狀 | 多選 |  |  | `daily_symptoms.symptom_code` |
| `checkin.notes` | 備註 | 文字 |  |  | `daily_checkins.notes` |

### 備忘錄（`memo_record`）

| 欄位代碼 | 名稱 | 型別 | 範圍 | 必填 | 寫入 |
|---|---|---|---|---|---|
| `memo.date` | 日期 | 日期 |  | 是 | `memos.memo_date` |
| `memo.body` | 內容 | 文字 |  | 是 | `memos.body` |
| `memo.source` | 來源 | 選項 | 3 個選項 | 是 | `memos.source` |
| `memo.category` | 分類 | 選項 | 6 個選項 | 是 | `memos.category` |

### 飲食紀錄（`nutrition_record`）

| 欄位代碼 | 名稱 | 型別 | 範圍 | 必填 | 寫入 |
|---|---|---|---|---|---|
| `nutrition.date` | 日期 | 日期 |  | 是 | `meals.meal_date` |
| `nutrition.meal_type` | 餐次 | 選項 | 4 個選項 | 是 | `meals.meal_type` |
| `nutrition.food` | 食物 | 對應清單 |  | 是 | `meal_items.food_id` |
| `nutrition.portion_count` | 份數 | 小數 | 0.1–100 |  | 換算後不單獨儲存 |
| `nutrition.portion_label` | 份量單位 | 文字 |  |  | 換算後不單獨儲存 |
| `nutrition.grams` | 份量 | 小數 | 0.1–5000 g | 是 | `meal_items.grams` |

### Posing 練習（`posing_record`）

| 欄位代碼 | 名稱 | 型別 | 範圍 | 必填 | 寫入 |
|---|---|---|---|---|---|
| `posing.date` | 日期 | 日期 |  | 是 | `posing_practices.practice_date` |
| `posing.pose` | 姿勢 | 對應清單 |  | 是 | `posing_practices.pose_code` |
| `posing.duration` | 練習時間 | 小數 | 0–300 min |  | `posing_practices.duration_min` |
| `posing.recording_count` | 錄影次數 | 整數 | 0–100 count |  | `posing_practices.recording_count` |
| `posing.notes` | 備註 | 文字 |  |  | `posing_practices.notes` |

<!-- END fields -->

## 5. 例子

| 說法 | 意圖 | 結果 |
|---|---|---|
| 今天上斜史密斯臥推六十公斤，十下三組，最後一組 RIR 一 | 單一動作 | 齊全 |
| 深蹲第一組 100 公斤 8 下，後兩組 90 公斤 10 下 | 單一動作 | 2 個 group，共 3 組 |
| 今天做了臥推，三組 | 單一動作 | 缺重量、次數；動作要選擇 |
| 今天體重六十七公斤，體脂百分之十五，骨骼肌三十三點五公斤 | 體組成 | 齊全 |
| 今天體重六十七公斤 | 每日狀態 | 只說體重時當成晨起體重，可先存 |
| 午餐吃了一碗白飯 | 飲食 | 有自訂份量就換算，否則請填克數 |
| Front Double Biceps 練十五分鐘，錄影三次，第三次比較穩 | Posing | 齊全，最後一句放備註 |
| 教練說拉背時肩胛先下沉 | 備忘錄 | 保留原話 |
| 上週平均體重多少 | 不支援 | 告知，保留文字 |
| 從下週開始進入增肌期 | 不支援（P2） | 告知，可改存成備忘 |
