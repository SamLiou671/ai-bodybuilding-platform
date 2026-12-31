# AI 健美平台：Phase 0 專案啟動

2026-12-31 · 草案，待確認

> 資料表的最新定義以 [`schema/`](../schema/README.md) 為準；備賽、備忘錄與月曆的變更見[整合紀錄](sasd/contest_prep_integration.md)，與本文不同時以整合紀錄為準。

## 結論

專案可行，建議第一版先做「紀錄、語音輸入、恢復、飲食紀錄」，AI 影片分析放第二版。Claude 可以把轉錄文字轉成固定欄位；Meta Muse 先用「分享文字」匯入，不直接串接。

進入 Phase 1 之前，需要你確認三件事：

1. **第一版範圍**：同意「MVP 優先順序」的 P0 與 P1 清單。
2. **語音轉文字服務**：同意先用 Google Cloud Speech-to-Text 做中英混說測試，再決定是否採用。
3. **飲食三題**：營養目標由誰設定、「一碗」換算幾克、外食是否用自訂食物。

流程以「AI 健美平台 App Wireframe」為準，畫面代號（例如 A4、F1）對應該畫布。

## 目標、範圍與優先順序

目標是讓健美選手用一段話完成紀錄，並在同一個 App 看到訓練、飲食和恢復的關係。初期給你個人使用，之後再支援教練管理多位選手。

### 系統模組

規格原本有四大系統，加上後來確認的兩個模組，共六個。

| 模組 | 內容 | 畫面 |
| --- | --- | --- |
| AI Posing Coach | 14 個姿勢、關節角度、對稱、穩定度、比較 | C1–C3 |
| AI Workout Analysis | 8 個動作、活動範圍、次數、節奏、軌跡 | C4–C5 |
| Body Composition & Periodization | 體組成、13 處圍度、週期、課表、比賽 | B5–B8、D1–D8 |
| Multi-AI Voice Assistant | 錄音、轉錄、意圖判斷、欄位填入、確認 | A1–A12、E1、E4 |
| Recovery & Health（新增） | 每日狀態、恢復分析、準備度、血壓血氧、排水 | F1–F6 |
| Nutrition & Diet（新增） | 飲食紀錄、食物資料庫、飲食規劃、熱量消耗 | G1–G9 |

### MVP 優先順序

第一版是 P0 加 P1。P0 完成後，App 不靠網路也能每天使用。

| 優先 | 功能 | 畫面 | 為什麼排這裡 |
| --- | --- | --- | --- |
| P0 | 首頁、選手檔案、訓練、身體測量、體組成 | B1–B6 | 所有分析的資料來源 |
| P0 | 每日狀態、恢復分析、每日紀錄 | F1–F3 | 每天最常用，計算簡單 |
| P0 | CSV 匯出、舊資料匯入 | E2、E5、E6 | 舊系統要停用，資料必須先搬過來 |
| P1 | 語音輸入到確認儲存、分享文字匯入 | A1–A12 | 核心特色，依賴 P0 的表單 |
| P1 | 飲食紀錄、食物資料庫 | G1–G4 | 可沿用同一套語音流程 |
| P2 | 週期、課表、比賽、進度與負荷 | D1–D8 | 需要累積資料 |
| P2 | 準備度、血壓血氧、皮脂、比例、飲食規劃 | B7–B8、F4–F6、G5–G9 | 進階分析 |
| P3 | Posing 與動作影片分析 | C1–C5 | 技術風險最高，獨立開發 |

首頁在第一版只顯示已有資料的項目；準備度、ACWR 等指標等對應模組完成後才出現。

### 不在範圍內

- 醫療診斷、用藥建議、限水或限鈉計畫。
- 從影片推測槓鈴重量或肌肉收縮。
- 即時語音對話、雲端同步、教練多人共用、iOS 版（第一版不做，之後再評估）。
- 舊系統格式的匯出。

## 語音整合與 AI 可行性

語音拆成兩步：先轉成文字，再由 AI 解析成欄位。兩步各用各的服務，換掉其中一個不影響另一個。

### 各服務查證結果（2026/12/31）

| 服務 | 查到的事實 | 判斷 |
| --- | --- | --- |
| Claude（解析） | [結構化輸出](https://platform.claude.com/docs/en/build-with-claude/structured-outputs)可依 JSON Schema 回傳；[支援地區](https://www.anthropic.com/legal/supported-regions)包含台灣 | 可行，第一版採用 |
| Claude（語音） | [Messages API](https://platform.claude.com/docs/en/api/http/messages/create) 說明的輸入是文字與圖片 | 不拿來轉錄，另外接語音服務 |
| Meta Muse（API） | 官方有 [Meta Model API](https://dev.meta.ai/docs/models.md)，含 `muse-spark-1.3` 與語音轉錄模型 `muse-voice-transcribe-1.0` | 技術上可做，先不排入第一版 |
| Meta Muse（地區） | [地區政策](https://dev.meta.ai/legal/geographic-use-policy)沒有把台灣列為限制地區，也沒有列出開放地區 | 待確認，要實際註冊才知道 |
| Google Speech-to-Text | [Chirp 3](https://docs.cloud.google.com/speech-to-text/docs/models/chirp-3) 可加入最多 1,000 個提示詞；一分鐘內的錄音適合用同步辨識 | 建議先測，可提示英文動作名稱 |
| 手機內建語音 | [裝置端辨識](https://developer.android.com/sdk/api_diff/31/changes/android.speech.SpeechRecognizer)的 API 從 Android 12（API 31）才有 | 測試機是 Android 9，不能當主要方案 |

Chirp 3 的台灣華語（`cmn-Hant-TW`）在 Google 的[語言清單](https://docs.cloud.google.com/speech-to-text/docs/speech-to-text-supported-languages?hl=zh-CN)中有列出，但中英夾雜的準確度**未測試**。

### 七個分析題

**Muse 如何取得語音資料？** 第一版不取得。使用者在 Muse 或其他 AI App 說完後，把文字「分享」到本 App。前提是該 App 有分享文字的功能，Muse 部分**未測試**；不行就改用複製貼上。

**Claude 如何把自然語言轉成 JSON？** 後端把轉錄文字和欄位 Schema 一起送給 Claude，要求只回傳符合 Schema 的 JSON。重量、次數等範圍仍由程式檢查，因為格式正確不代表內容正確。

**不同 AI 如何共用欄位 Schema？** 欄位只定義一份，由 App 控制。每個 Adapter 負責把這一份轉成該供應商要的格式，再把結果轉回來。

**JSON 如何對應 Android 表單？** 用固定的欄位代號對應，例如 `exercise.weight` 對到重量欄。不認得的代號一律丟棄，缺少的必填欄位標成橘色。

**如何確保不會重複寫入？** 三道防線：

1. 每筆待確認資料在手機產生唯一 ID，同一 ID 只能寫入一次。
2. 確認按鈕按下後立即鎖定，資料和狀態在同一個交易中更新。
3. 同一天有相同動作時，先問要保留兩筆、取代或不儲存。

**如何支援離線紀錄？** 手動輸入和所有計算都在手機完成。離線時錄音先存在手機，連線後才轉錄，並且仍要使用者確認。

**新增其他 AI 時如何不重寫核心？** 核心流程只認得 `VoiceAssistantProvider` 介面。新增供應商等於新增一個 Adapter、一筆設定和一組測試。

### Provider 介面

轉錄和解析分成兩種能力，供應商可以只提供其中一種。能力登錄表記錄每個供應商能做什麼，App 依此決定顯示哪些選項。

| 供應商 | 轉錄 | 解析 | 整合方式 | 狀態 |
| --- | --- | --- | --- | --- |
| Google Speech-to-Text | 有 | 無 | 後端 API | 第一版，待測 |
| Claude | 無 | 有 | 後端 API | 第一版 |
| Meta Muse | 有 | 有 | 分享文字；之後可接 API | 分享為第一版，API 待確認地區 |
| 其他 AI 助理 | 視供應商 | 視供應商 | 分享文字、剪貼簿 | 第一版 |
| 手機內建語音 | 視手機 | 無 | Android API | 選用 |

## 系統架構與資料流

手機上的 SQLite 是主要資料來源，後端只負責保管 API Key 和轉接 AI 服務。後端採 Modular Monolith，不拆微服務。

架構圖見 [README 的系統架構](../README.md#系統架構)。

### Android 與 FastAPI 的資料流

1. 手機錄音，使用者按停止後才上傳。
2. 後端把音訊送去轉錄，回傳文字，並刪除音訊。
3. 使用者可先修改文字，再送出解析。
4. 後端把文字和欄位 Schema 交給 Claude，檢查格式後回傳 JSON。
5. 手機再驗證一次欄位、單位和範圍，填入預覽表單。
6. 使用者確認，手機寫入 SQLite。後端不保存正式資料。

### 規格要調整的一點

規格的 `/voice/confirm`、`/voice/cancel`、`/voice/correct` 設計在後端，但規格也要求 SQLite 為主、離線可用。兩者衝突：若確認要經過後端，沒網路就不能儲存。

建議第一版把確認、取消和歷史紀錄做在手機上，後端只保留 `transcribe`、`parse`、`schema` 和 `validate`。語音更正沿用 `parse`，附上目前待確認的那一筆。

### SQLite 儲存架構

資料表依模組分開，都用 `athlete_id` 關聯選手。完整欄位在 Phase 2 的 Data Dictionary 定義。

| 群組 | 主要資料表 | 不可重複的條件 |
| --- | --- | --- |
| 選手 | `athletes` | `id` |
| 訓練 | `workout_sessions`、`exercise_entries`、`exercise_sets` | 每筆唯一 ID；同日同動作先詢問 |
| 身體 | `body_measurements`、`body_compositions`、`skinfold_records` | 選手＋日期 |
| 恢復與健康 | `daily_checkins`、`recovery_metrics`、`vital_records`、`water_response_records` | 每日類為選手＋日期；血壓為選手＋時間 |
| 營養 | `foods`、`food_portions`、`meals`、`meal_items`、`nutrition_targets` | 食物以來源＋編號 |
| 語音 | `voice_sessions`、`voice_transcripts`、`voice_parsed_records`、`voice_confirmation_logs` | 待確認 ID |
| 週期（P2） | `training_cycles`、`week_plans`、`plan_templates`、`competitions` | `id` |

對規格 PART 6 的三點調整：

- **`voice_field_mappings` 改放在程式碼**：欄位 Schema 要和 App 版本一致，放資料庫容易不同步。
- **`voice_provider_configs` 只存偏好**：不含 API Key，金鑰只在後端的密鑰管理服務。
- **`meal_items` 保存當時的營養數值**：食物資料庫更新後，舊紀錄不會跟著改變。

## 規格補充

原規格沒有的項目補在這裡，併入 Phase 1 的功能需求。

### 新增語音意圖

| Intent | 用途 | 必填欄位 | 優先 |
| --- | --- | --- | --- |
| `daily_checkin` | 每日狀態 | 日期、至少一項評分或體重 | P1 |
| `nutrition_record` | 飲食紀錄 | 日期、餐次、食物、份量 | P1 |
| `recovery_metric` | 睡眠時數、心率、HRV、痠痛 | 日期、至少一項數值 | P2 |
| `vital_record` | 血壓、血氧 | 時間、運動前或後、至少一項數值 | P2 |
| `water_response` | 排水反應 | 兩天的日期與體重 | P2 |

### 新增資料表的欄位

| 資料表 | 欄位 |
| --- | --- |
| `daily_checkins` | 體重、睡眠、壓力、自覺恢復、飲食、腸胃、訓練品質（各 1–5）、主訴、是否排水 |
| `recovery_metrics` | 睡眠時數、安靜心率、HRV、痠痛（1–10）、步數、有氧分鐘 |
| `vital_records` | 量測時間、`measurement_phase`（運動前／運動後）、活動內容、收縮壓、舒張壓、血氧、灌注指數 |
| `water_response_records` | 開始日期與體重、隔日體重、身體反應 |
| `meals`、`meal_items` | 餐次、食物、份量（g）、熱量、蛋白質、碳水、脂肪、纖維、鈉 |

### 固定規則

- **綜合恢復** =（睡眠 +（6 − 壓力）+ 自覺恢復）÷ 3。三項都有填才計算。
- **舊壓力分數換算** = 1 +（舊分數 − 1）× 4 ÷ 9。同一天兩種都有時，用原本的 1–5 分。
- **血壓分級只用運動前的數值**；運動後只顯示和運動前的差。
- **RIR 記在動作上**，不記在每一組。「最後一組 RIR 2」存成該動作 RIR 2，原句保留在轉錄文字。
- **肌群統計用 10 類**：胸、背、肩、二頭、三頭、股四頭、腿後、臀、小腿、腹。上胸、背闊肌等細項是標籤。
- **體脂率以 InBody 為主**，皮脂換算值另存，不進趨勢線。
- **體重同一天有兩個來源時**，以體組成紀錄為準，沿用舊系統規則。

### Posing 姿勢清單（14 項）

Front Position、Quarter Turn Right（1）、Quarter Turn Back、Quarter Turn Right（2）、Front Double Biceps、Front Lat Spread、Side Chest、Back Double Biceps、Rear Lat Spread、Side Triceps、Vacuum Pose、Abdominals and Thighs、Classic Pose（自選）、Individual Routine。

## 技術風險

最大的風險是範圍太大，其次是中英夾雜的語音辨識。兩者都能在寫大量程式前先驗證。

| 風險 | 影響 | 機率 | 處理方式 |
| --- | --- | --- | --- |
| 畫面有 54 個，一個人做不完 | 高 | 高 | 第一版只做 P0、P1；其餘只保留設計 |
| 中英夾雜的動作名稱、數字聽錯 | 高 | 高 | 先錄 50 句自己的語音測試；加入動作名稱提示詞；一律預覽確認 |
| 健康資料外洩 | 高 | 中 | 資料留在手機；上傳前告知；音訊轉錄後刪除；GitHub 不放真實資料 |
| API Key 外洩 | 高 | 中 | 金鑰只放後端，App 要登入才能呼叫，並限制用量 |
| Meta Muse API 在台灣不能用 | 低 | 不明 | 先用分享文字，不影響第一版 |
| 測試機是 Android 9，較新的裝置端語音不能用 | 中 | 已確認 | 用雲端轉錄；最低支援版本設為 Android 9 |
| AI 服務改版、停用或漲價 | 中 | 中 | Provider Adapter；模型名稱放設定檔 |
| 食物資料庫查不到外食 | 中 | 高 | 自訂食物與常用份量 |
| 影片分析受角度、光線影響 | 高 | 高 | 排在 P3；規定拍攝位置；數值標示為估計 |
| 新舊系統計算結果不同 | 中 | 中 | 用同一組資料比對，結果一致才停用舊系統 |

健康資料依台灣《個資法》可能屬於特種個資。只有你自己使用時風險較低；開放給其他選手前，應先請法律專業人士確認同意書與保管方式。

## Project Charter

| 項目 | 內容 |
| --- | --- |
| 專案名稱 | AI Bodybuilding Performance Platform |
| 目的 | 用語音快速記錄，把訓練、飲食、恢復放在同一個 App 分析 |
| 第一位使用者 | 專案擁有者本人（Classic Physique 選手） |
| 第一版交付物 | Android App、FastAPI 後端、舊資料匯入、CSV 匯出、測試報告 |
| 開發方式 | SASD；每階段確認後才進下一階段；初期 Modular Monolith |
| 技術 | Kotlin、Jetpack Compose、Room、FastAPI、Cloud Run、GitHub |
| 限制 | 離線可用、資料先確認再儲存、不虛構第三方 API |

### 成功標準

以下目標值是建議，請你調整：

- 關閉網路時，P0 的功能都能使用。
- 50 句測試語音中，至少 45 句不必修改重量、次數和組數。
- 沒有任何一筆資料在未確認時寫入，也沒有重複寫入。
- 舊資料匯入後，筆數與舊系統一致，抽查的計算結果相同。
- 你連續使用 14 天，每天都能完成紀錄。

### 利害關係人

| 角色 | 需要什麼 | 第一版 |
| --- | --- | --- |
| 選手（你） | 快速記錄、看懂恢復與進步 | 有 |
| 教練 | 查看多位選手 | 未來；先用 CSV |
| 開發者 | 清楚的規格與測試 | 有 |
| AI 供應商 | 遵守使用與資料政策 | 有 |

### 可行性

- **技術**：紀錄、計算、文字解析可行；中文語音要先測；影片分析風險最高。
- **費用**：主要是語音轉錄、Claude API 和 Cloud Run，都依用量計費。金額在 Phase 1 用你的實際使用次數估算。
- **人力**：取決於你每週能投入的時間，目前未知，所以路線圖只排順序，不寫日期。

### 路線圖

順序依規格的 Sprint，調整處是先做語音測試，並把舊資料匯入提前。

| 順序 | 內容 | 完成條件 |
| --- | --- | --- |
| 1 | Phase 1–3：需求、設計、技術規格 | 資料庫與欄位 Schema 經你確認 |
| 2 | 語音小測試：50 句錄音 | 決定用哪個轉錄服務 |
| 3 | Android 基礎、SQLite、選手檔案 | 離線可新增、修改、刪除 |
| 4 | 訓練、身體、每日狀態、恢復分析 | 計算結果與舊系統一致 |
| 5 | 舊資料匯入、CSV 匯出 | 筆數一致，衝突會詢問 |
| 6 | 語音流程、Claude、分享文字匯入 | 語音測試達標 |
| 7 | 飲食紀錄、食物資料庫 | 離線可查詢與記錄 |
| 8 | 第一版整合測試，連續使用 14 天 | 達到成功標準 |
| 9 | P2：週期、負荷、準備度、血壓、飲食規劃 | 另訂 |
| 10 | P3：Posing 與動作影片分析 | 另訂 |

## 決定紀錄

### 已決定（2026/12/31）

| 編號 | 決定 |
| --- | --- |
| 1 | RIR 每個動作記一個 |
| 2 | 一段話拆成多筆時，先存完整的，缺漏的留著補 |
| 3 | 身體測量用 13 處圍度 |
| 4 | 姿勢清單加入 Front 與 Rear Lat Spread |
| 6 | 週計畫自己排，另提供參考範本 |
| 7 | 原始音訊轉錄後刪除 |
| 8 | Meta Muse 先用分享文字匯入 |
| 9 | 血壓分運動（活動）前、後 |
| 10 | 綜合恢復用睡眠、壓力、自覺恢復平均 |
| 11 | 每日狀態、血壓血氧、排水補進規格 |
| 15 | 舊的 1–10 壓力分數換算成 1–5 |
| 16 | 肌群統計用 10 類，細項當標籤 |
| 17 | 體脂率以 InBody 為主 |
| 18 | 舊系統不再使用 |

### 暫定，等你確認

- [ ] 第 5 題：「下週開始」換算成下週一，每次仍請使用者確認日期
- [ ] 舊系統的「放後」血壓匯入到「運動後」
- [ ] 第 12 題：營養目標由你或教練手動設定
- [ ] 第 13 題：「一碗」「一份」由每個人自訂克數
- [ ] 第 14 題：外食先用自訂食物
- [ ] 姿勢清單保留規格的 Individual Routine
- [ ] 確認、取消、歷史紀錄做在手機上，不經過後端
