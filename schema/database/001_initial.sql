-- AI 健美管理平台：SQLite 資料結構 001（草案，待確認）
-- 相容 Android 9 的 SQLite 3.22：不使用 STRICT、UPSERT、generated column。
-- 共通規則：
--   id       TEXT，UUID，由手機產生
--   *_date   TEXT，YYYY-MM-DD，當地日期
--   *_at     TEXT，ISO 8601 UTC，例如 2026-12-31T04:30:00Z
--   沒有值就存 NULL，不用 0 或空字串代替
PRAGMA foreign_keys = ON;

-- ========== 選手與參考資料 ==========
CREATE TABLE athletes (
  id                     TEXT PRIMARY KEY NOT NULL,
  name                   TEXT NOT NULL,
  sex                    TEXT CHECK (sex IN ('M','F')),
  birth_year             INTEGER,
  height_cm              REAL CHECK (height_cm > 0),
  division               TEXT,
  prep_phase             TEXT NOT NULL DEFAULT 'offseason' CHECK (prep_phase IN ('offseason','prep','peak_week','recovery')),
  prep_start_date        TEXT,
  activity_factor        REAL,
  target_stage_weight_kg REAL,
  weight_class_cap_kg    REAL,
  created_at             TEXT NOT NULL,
  updated_at             TEXT NOT NULL
);

-- 每週組數等統計只用這 10 類
CREATE TABLE muscle_groups (
  code       TEXT PRIMARY KEY NOT NULL,
  name_zh    TEXT NOT NULL UNIQUE,
  sort_order INTEGER NOT NULL
);

CREATE TABLE exercises (
  id                TEXT PRIMARY KEY NOT NULL,
  name_en           TEXT NOT NULL UNIQUE,
  name_zh           TEXT NOT NULL,
  muscle_group_code TEXT NOT NULL REFERENCES muscle_groups(code),
  detail_tag        TEXT,                       -- 上胸、背闊肌等細項，只當標籤
  is_custom         INTEGER NOT NULL DEFAULT 0 CHECK (is_custom IN (0,1))
);

-- 次要肌群只作紀錄，不計組數
CREATE TABLE exercise_secondary_muscles (
  exercise_id       TEXT NOT NULL REFERENCES exercises(id) ON DELETE CASCADE,
  muscle_group_code TEXT NOT NULL REFERENCES muscle_groups(code),
  PRIMARY KEY (exercise_id, muscle_group_code)
);

CREATE TABLE poses (
  code       TEXT PRIMARY KEY NOT NULL,
  name_en    TEXT NOT NULL,
  sort_order INTEGER NOT NULL
);

-- ========== 訓練 ==========
CREATE TABLE workout_sessions (
  id           TEXT PRIMARY KEY NOT NULL,
  athlete_id   TEXT NOT NULL REFERENCES athletes(id) ON DELETE CASCADE,
  session_date TEXT NOT NULL,
  label        TEXT,                            -- 推、拉、腿
  duration_min INTEGER CHECK (duration_min >= 0),
  overall_rpe  REAL CHECK (overall_rpe BETWEEN 1 AND 10),
  notes        TEXT,
  created_at   TEXT NOT NULL,
  updated_at   TEXT NOT NULL
);
CREATE INDEX idx_workout_sessions_date ON workout_sessions(athlete_id, session_date);

CREATE TABLE exercise_entries (
  id          TEXT PRIMARY KEY NOT NULL,
  session_id  TEXT NOT NULL REFERENCES workout_sessions(id) ON DELETE CASCADE,
  exercise_id TEXT NOT NULL REFERENCES exercises(id),
  position    INTEGER NOT NULL DEFAULT 1,
  rir         INTEGER CHECK (rir BETWEEN 0 AND 10),  -- 每個動作一個，不分組
  is_key_lift  INTEGER NOT NULL DEFAULT 0 CHECK (is_key_lift IN (0,1)),  -- 用來追蹤力量趨勢
  is_planned   INTEGER NOT NULL DEFAULT 0 CHECK (is_planned IN (0,1)),
  is_completed INTEGER NOT NULL DEFAULT 1 CHECK (is_completed IN (0,1)),
  notes       TEXT,
  created_at  TEXT NOT NULL,
  updated_at  TEXT NOT NULL
);
CREATE INDEX idx_exercise_entries_session ON exercise_entries(session_id);
CREATE INDEX idx_exercise_entries_exercise ON exercise_entries(exercise_id);

CREATE TABLE exercise_sets (
  id         TEXT PRIMARY KEY NOT NULL,
  entry_id   TEXT NOT NULL REFERENCES exercise_entries(id) ON DELETE CASCADE,
  set_number INTEGER NOT NULL CHECK (set_number >= 1),
  weight_kg  REAL CHECK (weight_kg BETWEEN 0 AND 1000), -- 徒手為 0；舊資料沒填為 NULL
  reps       INTEGER CHECK (reps >= 0),
  UNIQUE (entry_id, set_number)
);

-- ========== 身體 ==========
CREATE TABLE body_compositions (
  id                 TEXT PRIMARY KEY NOT NULL,
  athlete_id         TEXT NOT NULL REFERENCES athletes(id) ON DELETE CASCADE,
  record_date        TEXT NOT NULL,
  source             TEXT NOT NULL DEFAULT 'inbody' CHECK (source IN ('inbody','manual','legacy_import')),
  weight_kg          REAL CHECK (weight_kg > 0),
  body_fat_pct       REAL CHECK (body_fat_pct BETWEEN 0 AND 100),
  skeletal_muscle_kg REAL CHECK (skeletal_muscle_kg > 0),
  visceral_fat_level INTEGER,
  body_water_pct     REAL CHECK (body_water_pct BETWEEN 0 AND 100),
  created_at         TEXT NOT NULL,
  updated_at         TEXT NOT NULL,
  UNIQUE (athlete_id, record_date, source)
);

CREATE TABLE body_measurements (
  id                 TEXT PRIMARY KEY NOT NULL,
  athlete_id         TEXT NOT NULL REFERENCES athletes(id) ON DELETE CASCADE,
  record_date        TEXT NOT NULL,
  neck_cm            REAL,
  shoulder_cm        REAL,
  chest_cm           REAL,
  waist_cm           REAL,
  hip_cm             REAL,
  upper_arm_left_cm  REAL,
  upper_arm_right_cm REAL,
  forearm_cm         REAL,
  thigh_left_cm      REAL,
  thigh_right_cm     REAL,
  calf_left_cm       REAL,
  calf_right_cm      REAL,
  wrist_cm           REAL,
  created_at         TEXT NOT NULL,
  updated_at         TEXT NOT NULL,
  UNIQUE (athlete_id, record_date)
);

-- 換算的體脂率只當參考，不進首頁與趨勢線
CREATE TABLE skinfold_records (
  id                 TEXT PRIMARY KEY NOT NULL,
  athlete_id         TEXT NOT NULL REFERENCES athletes(id) ON DELETE CASCADE,
  record_date        TEXT NOT NULL,
  chest_mm           REAL,
  midaxillary_mm     REAL,
  triceps_mm         REAL,
  subscapular_mm     REAL,
  abdomen_mm         REAL,
  suprailiac_mm      REAL,
  thigh_mm           REAL,
  created_at         TEXT NOT NULL,
  updated_at         TEXT NOT NULL,
  UNIQUE (athlete_id, record_date)
);

-- ========== 恢復與健康 ==========
-- 早上填一次，傍晚可再補白天精神等欄位，都更新同一列
CREATE TABLE daily_checkins (
  id                 TEXT PRIMARY KEY NOT NULL,
  athlete_id         TEXT NOT NULL REFERENCES athletes(id) ON DELETE CASCADE,
  checkin_date       TEXT NOT NULL,
  weight_kg          REAL CHECK (weight_kg > 0),
  -- 睡眠：原始資料
  watch_sleep_score  REAL CHECK (watch_sleep_score BETWEEN 0 AND 100), -- 沒測到為 NULL，不可填 0
  watch_model        TEXT,
  sleep_self         INTEGER CHECK (sleep_self BETWEEN 1 AND 5),
  sleep_hours        REAL CHECK (sleep_hours BETWEEN 0 AND 24),
  bed_time           TEXT,                       -- YYYY-MM-DDTHH:MM，當地時間
  wake_time          TEXT,
  daytime_alertness  INTEGER CHECK (daytime_alertness BETWEEN 1 AND 5),
  -- 睡眠：計算結果（1–5，存完整數值）
  sleep_score        REAL CHECK (sleep_score BETWEEN 1 AND 5),
  sleep_source       TEXT CHECK (sleep_source IN ('watch','self_full','self_basic','legacy_self')),
  -- 自評 1–5
  stress             INTEGER CHECK (stress BETWEEN 1 AND 5),           -- 5 = 壓力最大
  legacy_stress_10   INTEGER CHECK (legacy_stress_10 BETWEEN 1 AND 10), -- 舊系統原始值
  self_recovery      INTEGER CHECK (self_recovery BETWEEN 1 AND 5),
  hunger             INTEGER CHECK (hunger BETWEEN 1 AND 5),           -- 5 = 最餓
  energy             INTEGER CHECK (energy BETWEEN 1 AND 5),
  mood               INTEGER CHECK (mood BETWEEN 1 AND 5),
  digestion          INTEGER CHECK (digestion BETWEEN 1 AND 5),
  diet_score         INTEGER CHECK (diet_score BETWEEN 1 AND 5),
  training_score     INTEGER CHECK (training_score BETWEEN 1 AND 5),
  bloating           INTEGER CHECK (bloating IN (0,1)),
  water_manipulation INTEGER NOT NULL DEFAULT 0 CHECK (water_manipulation IN (0,1)),
  notes              TEXT,
  created_at         TEXT NOT NULL,
  updated_at         TEXT NOT NULL,
  UNIQUE (athlete_id, checkin_date)
);

-- 症狀代碼見 rules/safety.json；警示症狀會停止所有調整建議
CREATE TABLE daily_symptoms (
  checkin_id   TEXT NOT NULL REFERENCES daily_checkins(id) ON DELETE CASCADE,
  symptom_code TEXT NOT NULL,
  PRIMARY KEY (checkin_id, symptom_code)
);

CREATE TABLE recovery_metrics (
  id             TEXT PRIMARY KEY NOT NULL,
  athlete_id     TEXT NOT NULL REFERENCES athletes(id) ON DELETE CASCADE,
  record_date    TEXT NOT NULL,
  resting_hr_bpm INTEGER,
  hrv_ms         REAL,
  soreness       INTEGER CHECK (soreness BETWEEN 1 AND 10),
  steps          INTEGER,
  cardio_min     INTEGER,
  created_at     TEXT NOT NULL,
  updated_at     TEXT NOT NULL,
  UNIQUE (athlete_id, record_date)
);

CREATE TABLE vital_records (
  id                TEXT PRIMARY KEY NOT NULL,
  athlete_id        TEXT NOT NULL REFERENCES athletes(id) ON DELETE CASCADE,
  record_date       TEXT NOT NULL,
  record_time       TEXT,                        -- HH:MM，舊資料沒有時間
  measurement_phase TEXT NOT NULL CHECK (measurement_phase IN ('pre_activity','post_activity')),
  activity_note     TEXT,
  systolic_mmhg     INTEGER,
  diastolic_mmhg    INTEGER,
  spo2_pct          REAL CHECK (spo2_pct BETWEEN 0 AND 100),
  perfusion_index   REAL,
  created_at        TEXT NOT NULL,
  updated_at        TEXT NOT NULL
);
CREATE INDEX idx_vital_records_date ON vital_records(athlete_id, record_date);

CREATE TABLE water_response_records (
  id                  TEXT PRIMARY KEY NOT NULL,
  athlete_id          TEXT NOT NULL REFERENCES athletes(id) ON DELETE CASCADE,
  start_date          TEXT NOT NULL,
  start_weight_kg     REAL NOT NULL CHECK (start_weight_kg > 0),
  next_day_weight_kg  REAL CHECK (next_day_weight_kg > 0),
  body_response       TEXT,
  created_at          TEXT NOT NULL,
  updated_at          TEXT NOT NULL,
  UNIQUE (athlete_id, start_date)
);

-- ========== 營養 ==========
CREATE TABLE foods (
  id                TEXT PRIMARY KEY NOT NULL,
  source            TEXT NOT NULL CHECK (source IN ('tfda','custom')),
  source_code       TEXT,                        -- 食藥署整合編號；自訂食物為 NULL
  owner_athlete_id  TEXT REFERENCES athletes(id) ON DELETE CASCADE, -- 只有自訂食物才有
  name_zh           TEXT NOT NULL,
  alias             TEXT,
  kcal_per_100g     REAL,
  protein_per_100g  REAL,
  carb_per_100g     REAL,
  fat_per_100g      REAL,
  fiber_per_100g    REAL,
  sodium_mg_per_100g REAL,
  UNIQUE (source, source_code)
);
CREATE INDEX idx_foods_name ON foods(name_zh);

-- 每個人自訂「一碗」「一份」是幾克
CREATE TABLE food_portions (
  id         TEXT PRIMARY KEY NOT NULL,
  athlete_id TEXT NOT NULL REFERENCES athletes(id) ON DELETE CASCADE,
  food_id    TEXT NOT NULL REFERENCES foods(id) ON DELETE CASCADE,
  label      TEXT NOT NULL,
  grams      REAL NOT NULL CHECK (grams > 0),
  UNIQUE (athlete_id, food_id, label)
);

CREATE TABLE meals (
  id         TEXT PRIMARY KEY NOT NULL,
  athlete_id TEXT NOT NULL REFERENCES athletes(id) ON DELETE CASCADE,
  meal_date  TEXT NOT NULL,
  meal_type  TEXT NOT NULL CHECK (meal_type IN ('breakfast','lunch','dinner','snack')),
  notes      TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
CREATE INDEX idx_meals_date ON meals(athlete_id, meal_date);

-- 營養數值存當時的快照，食物資料庫更新後舊紀錄不變
CREATE TABLE meal_items (
  id         TEXT PRIMARY KEY NOT NULL,
  meal_id    TEXT NOT NULL REFERENCES meals(id) ON DELETE CASCADE,
  food_id    TEXT REFERENCES foods(id) ON DELETE SET NULL,
  food_name  TEXT NOT NULL,
  grams      REAL NOT NULL CHECK (grams > 0),
  kcal       REAL,
  protein_g  REAL,
  carb_g     REAL,
  fat_g      REAL,
  fiber_g    REAL,
  sodium_mg  REAL
);
CREATE INDEX idx_meal_items_meal ON meal_items(meal_id);

-- 只有每日總量的資料：舊系統匯入，或只記飲水。同一天有 meal_items 時，熱量與營養素以 meal_items 加總為準
CREATE TABLE daily_nutrition_totals (
  id          TEXT PRIMARY KEY NOT NULL,
  athlete_id  TEXT NOT NULL REFERENCES athletes(id) ON DELETE CASCADE,
  record_date TEXT NOT NULL,
  kcal        REAL,
  protein_g   REAL,
  carb_g      REAL,
  fat_g       REAL,
  fiber_g     REAL,
  water_ml    REAL,
  sodium_mg   REAL,
  day_type    TEXT NOT NULL DEFAULT 'normal' CHECK (day_type IN ('normal','refeed','diet_break')), -- 解讀體重時要納入
  created_at  TEXT NOT NULL,
  updated_at  TEXT NOT NULL,
  UNIQUE (athlete_id, record_date)
);

-- 目標由選手或教練填寫，App 不自動產生
CREATE TABLE nutrition_targets (
  id             TEXT PRIMARY KEY NOT NULL,
  athlete_id     TEXT NOT NULL REFERENCES athletes(id) ON DELETE CASCADE,
  effective_from TEXT NOT NULL,
  applies_to     TEXT NOT NULL DEFAULT 'all' CHECK (applies_to IN ('all','training','rest','refeed','diet_break')),
  kcal           REAL,
  protein_g      REAL,
  carb_g         REAL,
  fat_g          REAL,
  UNIQUE (athlete_id, effective_from, applies_to)
);

-- ========== Posing 練習與比賽 ==========
CREATE TABLE posing_practices (
  id              TEXT PRIMARY KEY NOT NULL,
  athlete_id      TEXT NOT NULL REFERENCES athletes(id) ON DELETE CASCADE,
  practice_date   TEXT NOT NULL,
  pose_code       TEXT NOT NULL REFERENCES poses(code),
  duration_min    REAL CHECK (duration_min >= 0),
  recording_count INTEGER CHECK (recording_count >= 0),
  notes           TEXT,                          -- 主觀紀錄，不能取代影片分析
  created_at      TEXT NOT NULL,
  updated_at      TEXT NOT NULL
);
CREATE INDEX idx_posing_practices_date ON posing_practices(athlete_id, practice_date);

CREATE TABLE competitions (
  id         TEXT PRIMARY KEY NOT NULL,
  athlete_id TEXT NOT NULL REFERENCES athletes(id) ON DELETE CASCADE,
  name       TEXT,
  event_date TEXT NOT NULL,
  division   TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

-- ========== 每週 Check-in 與備賽分析 ==========
-- 腰圍與圍度存 body_measurements，皮脂存 skinfold_records，體脂與骨骼肌存 body_compositions，用日期對應
CREATE TABLE weekly_checkins (
  id                 TEXT PRIMARY KEY NOT NULL,
  athlete_id         TEXT NOT NULL REFERENCES athletes(id) ON DELETE CASCADE,
  week_of            TEXT NOT NULL,               -- 該週週一
  checkin_date       TEXT NOT NULL,
  conditioning_score INTEGER CHECK (conditioning_score BETWEEN 1 AND 5),
  fullness_score     INTEGER CHECK (fullness_score BETWEEN 1 AND 5),
  symmetry_score     INTEGER CHECK (symmetry_score BETWEEN 1 AND 5),
  photo_trend        TEXT CHECK (photo_trend IN ('improved','same','worse')), -- 與上週照片相比，由人判斷
  scored_by          TEXT CHECK (scored_by IN ('self','coach')),
  lagging_areas_json TEXT NOT NULL DEFAULT '[]',
  menstrual_status   TEXT,                        -- 敏感資料，只在 sex = 'F' 顯示，選填
  coach_notes        TEXT,
  created_at         TEXT NOT NULL,
  updated_at         TEXT NOT NULL,
  UNIQUE (athlete_id, week_of)
);

-- 照片只存在 App 私有目錄，資料庫只記路徑
CREATE TABLE checkin_photos (
  id                TEXT PRIMARY KEY NOT NULL,
  weekly_checkin_id TEXT NOT NULL REFERENCES weekly_checkins(id) ON DELETE CASCADE,
  pose_code         TEXT NOT NULL REFERENCES poses(code),
  file_path         TEXT NOT NULL,
  created_at        TEXT NOT NULL
);

-- 每則建議都保留當時的數據與規則編號
CREATE TABLE prep_suggestions (
  id                 TEXT PRIMARY KEY NOT NULL,
  athlete_id         TEXT NOT NULL REFERENCES athletes(id) ON DELETE CASCADE,
  week_of            TEXT NOT NULL,
  rule_id            INTEGER NOT NULL,
  rules_version      TEXT NOT NULL,
  metrics_json       TEXT NOT NULL,
  suggestion         TEXT NOT NULL,
  needs_coach_review INTEGER NOT NULL DEFAULT 1 CHECK (needs_coach_review IN (0,1)),
  safety_alert       INTEGER NOT NULL DEFAULT 0 CHECK (safety_alert IN (0,1)),
  decision           TEXT CHECK (decision IN ('accepted','rejected','deferred')),
  created_at         TEXT NOT NULL
);
CREATE INDEX idx_prep_suggestions_week ON prep_suggestions(athlete_id, week_of);

-- ========== 備忘錄 ==========
-- 一天可有多則。月曆直接依各表日期查詢，不另外建立月曆資料表
CREATE TABLE memos (
  id         TEXT PRIMARY KEY NOT NULL,
  athlete_id TEXT NOT NULL REFERENCES athletes(id) ON DELETE CASCADE,
  memo_date  TEXT NOT NULL,                       -- 預設輸入當天，可修改
  body       TEXT NOT NULL CHECK (length(trim(body)) > 0),
  source     TEXT NOT NULL DEFAULT 'coach' CHECK (source IN ('coach','self','other')),
  category   TEXT NOT NULL DEFAULT 'general' CHECK (category IN ('training','nutrition','posing','recovery','concept','general')),
  input_mode TEXT NOT NULL CHECK (input_mode IN ('manual','voice','shared_text')),
  is_pinned  INTEGER NOT NULL DEFAULT 0 CHECK (is_pinned IN (0,1)),
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
CREATE INDEX idx_memos_date ON memos(athlete_id, memo_date);

-- ========== 每日未完成提醒 ==========
-- 項目與「怎樣算完成」定義在 rules/reminders.json。是否完成由各資料表即時判斷，不另外存狀態
CREATE TABLE reminder_settings (
  athlete_id TEXT NOT NULL REFERENCES athletes(id) ON DELETE CASCADE,
  item_code  TEXT NOT NULL,
  enabled    INTEGER NOT NULL DEFAULT 1 CHECK (enabled IN (0,1)),
  weekdays   TEXT NOT NULL DEFAULT '1,2,3,4,5,6,7',  -- 1 = 週一；訓練日、每週 Check-in 的星期
  PRIMARY KEY (athlete_id, item_code)
);

-- 一天最多兩次通知；沒有未完成項目就不通知
CREATE TABLE reminder_times (
  athlete_id TEXT NOT NULL REFERENCES athletes(id) ON DELETE CASCADE,
  slot       TEXT NOT NULL CHECK (slot IN ('morning','evening')),
  notify_at  TEXT NOT NULL,                       -- HH:MM，當地時間
  enabled    INTEGER NOT NULL DEFAULT 1 CHECK (enabled IN (0,1)),
  PRIMARY KEY (athlete_id, slot)
);

-- 使用者按「今天跳過」；只影響當天，不算完成
CREATE TABLE reminder_skips (
  athlete_id TEXT NOT NULL REFERENCES athletes(id) ON DELETE CASCADE,
  skip_date  TEXT NOT NULL,
  item_code  TEXT NOT NULL,
  created_at TEXT NOT NULL,
  PRIMARY KEY (athlete_id, skip_date, item_code)
);

-- ========== 語音 ==========
CREATE TABLE voice_sessions (
  id                     TEXT PRIMARY KEY NOT NULL,
  athlete_id             TEXT NOT NULL REFERENCES athletes(id) ON DELETE CASCADE,
  input_mode             TEXT NOT NULL CHECK (input_mode IN ('after_recording','shared_text','clipboard')),
  transcription_provider TEXT,                   -- 分享文字時為 NULL
  parsing_provider       TEXT,
  status                 TEXT NOT NULL CHECK (status IN ('recorded','transcribing','transcribed','parsing','awaiting_confirmation','completed','cancelled','failed')),
  audio_path             TEXT,                   -- 轉錄後刪檔並清成 NULL
  audio_deleted_at       TEXT,
  started_at             TEXT NOT NULL,
  ended_at               TEXT
);

CREATE TABLE voice_transcripts (
  id              TEXT PRIMARY KEY NOT NULL,
  session_id      TEXT NOT NULL REFERENCES voice_sessions(id) ON DELETE CASCADE,
  transcript_text TEXT NOT NULL,
  edited_text     TEXT,
  language        TEXT,
  created_at      TEXT NOT NULL
);

-- id 就是「待確認 ID」。確認後，正式紀錄沿用同一個 id 當主鍵，重複確認會被主鍵擋下
CREATE TABLE voice_parsed_records (
  id                  TEXT PRIMARY KEY NOT NULL,
  session_id          TEXT NOT NULL REFERENCES voice_sessions(id) ON DELETE CASCADE,
  intent              TEXT NOT NULL,
  schema_version      INTEGER NOT NULL,
  parsed_json         TEXT NOT NULL,
  missing_fields_json TEXT NOT NULL DEFAULT '[]',
  confidence          REAL CHECK (confidence BETWEEN 0 AND 1),
  validation_status   TEXT NOT NULL CHECK (validation_status IN ('valid','incomplete','invalid')),
  confirmation_status TEXT NOT NULL DEFAULT 'pending' CHECK (confirmation_status IN ('pending','confirmed','cancelled')),
  target_table        TEXT,
  created_at          TEXT NOT NULL,
  resolved_at         TEXT
);
CREATE INDEX idx_voice_parsed_status ON voice_parsed_records(confirmation_status);

CREATE TABLE voice_confirmation_logs (
  id               TEXT PRIMARY KEY NOT NULL,
  parsed_record_id TEXT NOT NULL REFERENCES voice_parsed_records(id) ON DELETE CASCADE,
  action           TEXT NOT NULL CHECK (action IN ('confirm','edit','correct','delete','cancel','keep_both','replace')),
  original_data    TEXT,
  modified_data    TEXT,
  created_at       TEXT NOT NULL
);

-- 只存偏好。API Key 一律放後端
CREATE TABLE provider_preferences (
  provider_name TEXT PRIMARY KEY NOT NULL,
  capability    TEXT NOT NULL CHECK (capability IN ('transcription','parsing','both','text_import')),
  enabled       INTEGER NOT NULL DEFAULT 1 CHECK (enabled IN (0,1)),
  settings_json TEXT
);

-- ========== 舊資料匯入 ==========
CREATE TABLE import_batches (
  id             TEXT PRIMARY KEY NOT NULL,
  athlete_id     TEXT NOT NULL REFERENCES athletes(id) ON DELETE CASCADE,
  file_type      TEXT NOT NULL CHECK (file_type IN ('json_backup','excel_template','csv','inbody_csv')),
  file_name      TEXT,
  added_count    INTEGER NOT NULL DEFAULT 0,
  skipped_count  INTEGER NOT NULL DEFAULT 0,
  conflict_count INTEGER NOT NULL DEFAULT 0,
  created_at     TEXT NOT NULL
);

-- 舊系統一筆可能拆到多張表，所以用三個欄位當主鍵；同一個檔案重匯不會重複
CREATE TABLE import_id_map (
  legacy_id    TEXT NOT NULL,
  target_table TEXT NOT NULL,
  target_id    TEXT NOT NULL,
  batch_id     TEXT NOT NULL REFERENCES import_batches(id) ON DELETE CASCADE,
  PRIMARY KEY (legacy_id, target_table, target_id)
);
