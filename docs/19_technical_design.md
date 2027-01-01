# 19 技術設計

- 階段：Phase 3 技術設計 · 日期：2027-01-01 · 狀態：草稿，待確認
- 分工見[系統架構](07_system_architecture.md)，安全見[安全設計](15_security.md)，上線見[部署設計](18_deployment.md)

## 1. Android 技術選擇

| 項目 | 選擇 | 原因 |
|---|---|---|
| 系統版本 | 最低 API 28，目標 API 36 | 測試機是 Android 9；API 36 是 Google Play 目前的要求 |
| 畫面 | Jetpack Compose、Material 3 | 規格指定 |
| 資料庫 | Room 2.8.x，用系統內建 SQLite | 已避開 Android 9 不支援的語法 |
| 非同步 | Kotlin Coroutines、Flow | 資料改變時畫面自動更新 |
| 網路 | OkHttp、kotlinx.serialization | 只有 6 個 API，不需要更大的套件 |
| 元件組裝 | 手動（一個 `AppContainer`） | 專案小；之後覺得麻煩再換成 Hilt |
| 圖表 | Compose Canvas 自己畫 | 第一版只有折線與長條圖 |
| 設定 | DataStore | 官方做法 |
| 背景上傳 | 不使用 | 離線錄音由使用者按重試 |

套件的確切版本在 M0 建立專案時鎖定，寫在同一個版本檔（`libs.versions.toml`）。

Gradle 模組不一次建好 14 個。做到哪個功能，才建立那個模組。

## 2. 資料庫

1. `schema/database/001_initial.sql` 是標準。自動測試比對 Room 產生的資料表，欄位名稱、型別、必填與索引要相同。
2. Room 不支援 `CHECK`。範圍由 `ValidationEngine` 檢查，所有寫入都要先經過它，手動表單也一樣。
3. 每次連線都開啟外鍵檢查。
4. 參考資料（動作、姿勢、肌群）在第一次建立資料庫時，由 `schema/seed` 匯入。更新 App 時可新增，不覆蓋使用者的自訂動作。
5. 食藥署食物在 M7 轉成 App 內建檔案。來源與授權標示放在設定頁。
6. 升級一律寫 migration。**禁止使用會清空資料的自動重建選項。**

計算結果不存資料庫，例外是 `sleep_score` 與 `meal_items` 的營養素，因為要保留當時的數值。

## 3. 語音：手機端

| 項目 | 設計 |
|---|---|
| 格式 | WAV，16 kHz、單聲道、16-bit |
| 大小 | 55 秒約 1.8 MB |
| 為什麼不壓縮 | Android 9 不支援錄成 OGG Opus；WAV 也最容易檢查音量 |
| 沒聲音 | 音量一直低於門檻就不上傳；門檻在 V0 用實際錄音決定 |
| 中斷 | 來電或離開 App 時停止，保留已錄內容 |
| 狀態保存 | 每一步都寫入 `voice_sessions`，App 被關掉也能接續 |

## 4. 語音：後端

```mermaid
flowchart LR
  req["請求"] --> auth["檢查連線碼"] --> limit["檢查用量"] --> size["檢查大小與格式"]
  size --> svc["Service"] --> adp["Adapter"]
  adp --> val["檢查 AI 回應"] --> res["回應"]
```

| 項目 | 選擇 |
|---|---|
| 框架 | FastAPI、Pydantic |
| 呼叫 AI | 官方 Python SDK（Google Cloud Speech、Anthropic） |
| 測試 | pytest，用 `FakeAdapter` |
| 資料庫 | 無。原規格的 PostgreSQL 第一版不需要 |
| `schema/` | 建立映像時一起放進去，啟動時檢查能否讀取 |

目錄：`api`（路由）、`services`（流程）、`integrations`（Adapter）、`schemas`（請求與回應格式）。原本的 `repositories`、`models`、`migrations` 是資料庫用的，第一版不使用。

## 5. 轉錄

- **先用免費的手機語音辨識。** App 呼叫 Android 的 `SpeechRecognizer`，或讓使用者在文字框用鍵盤麥克風。文字之後的解析、預覽與確認都不變。
- 這種做法不需要錄音上傳到我們的後端，但多數手機仍會把聲音傳給手機的語音服務（通常是 Google）。同意畫面要寫明。
- 免費做法沒有通過 V0 測試，才使用雲端轉錄。以下是雲端轉錄的設計。
- 雲端服務：先測 Azure Speech 免費方案，再測 Google Speech-to-Text V2 `chirp_3`（`us` 區域）。
- 語言：V0 比較兩種設定，只設台灣中文，以及台灣中文加英文。官方沒有寫明支援一句話中英夾雜，所以一定要實測。
- 提示詞：只放動作與姿勢的中英文名稱，約 100 個。官方提醒太長又不相關的清單會降低準確度。
- 數字：「九十公斤」與「90 公斤」都接受，由解析步驟統一。

## 6. 解析

| 項目 | 設計 |
|---|---|
| 服務 | Claude Messages API，結構化輸出（`output_config.format`） |
| 候選模型 | 先測 Claude Haiku 5.5；多填或正確率不合格，再測 Claude Sonnet 5.6 |
| 不選用 | Claude Opus 5.6、Fable、Mythos 系列，因為要保存內容 30 天 |
| 欄位代碼 | 由 `schema/fields` 自動放進 Schema 的選項清單 |
| 回應檢查 | 停止原因 → JSON → 欄位代碼 → 原話是否存在 → 可重複欄位 |

其他模型也不代表完全不保存。實際規定以供應商政策為準，寫進同意畫面。

## 7. CSV 匯出

| 項目 | 規則 |
|---|---|
| 檔案 | 每類一個 CSV，包成一個 ZIP，用系統的檔案選擇器儲存 |
| 編碼 | UTF-8 加 BOM，Excel 才會正確顯示中文 |
| 欄名 | 英文代碼加單位，例如 `weight_kg`；另附一份中文說明檔 |
| 訓練 | 一列一組，方便樞紐分析 |
| 空值 | 空白，不寫 0 或 NULL |
| 安全 | 文字欄位以 `=`、`+`、`-`、`@` 開頭時，前面加單引號，避免被當成公式 |

第一版只匯出有資料的類別。「週期規劃」與「分析結果」在第二版加入。

## 8. 備份與還原

備份檔是一個加密檔，內含資料庫檔、體態照片與清單（App 版本、資料庫版本、各表筆數、雜湊值）。不含錄音與連線碼。

**備份**：停止寫入 → 合併暫存紀錄 → 複製資料庫 → 加密 → 存到使用者選的位置 → 重新讀一次確認可以解開。

**還原**：

1. 輸入密碼並解密到暫存位置。
2. 檢查雜湊值、資料庫完整性與版本。備份來自較新的 App 時，請使用者先更新。
3. 顯示備份日期與各類筆數，說明會取代目前全部資料。
4. 確認後先保留目前的資料庫，再換成備份。
5. 打開時自動執行 migration。失敗就換回原本的資料庫。

選擇備份資料庫檔而不是 JSON，因為舊備份可以直接用同一套 migration 升級，不必另外寫一套轉換。

## 9. 提醒

- 用 `AlarmManager` 的非精確鬧鐘，不需要特殊權限。可能晚幾分鐘。
- 時間到時才查詢未完成項目；沒有就不通知。
- 手機重新開機、改時區或更新 App 後重新設定。
- Android 13 以上要詢問通知權限。
- 部分廠牌的省電功能會擋住通知，**未測試**。設定頁顯示上次執行時間，方便查問題。

## 10. 影片分析

P3 才設計細節。第一版不加入 MediaPipe 或 OpenCV，避免安裝檔變大。

## 11. 還沒測試的假設

| 假設 | 何時測 | 不成立時 |
|---|---|---|
| 手機鍵盤語音輸入聽得懂中英夾雜的動作名稱 | V0 | 依序測 Azure、離線模型、Google |
| Haiku 5.5 不會多填欄位 | V0 | 改用 Sonnet 5.6 |
| 停止錄音到預覽在 15 秒內 | M9 | 先喚醒後端 |
| Android 9 手機備份不會太慢 | M4 | 顯示進度 |
| 通知準時出現 | M6 | 引導關閉省電限制 |

來源：[Room](https://developer.android.com/jetpack/androidx/releases/room)、[目標 API 要求](https://developer.android.com/google/play/requirements/target-sdk)、[Chirp 3](https://docs.cloud.google.com/speech-to-text/docs/models/chirp-3)、[Claude 結構化輸出](https://platform.claude.com/docs/en/build-with-claude/structured-outputs)。2027-01-01 查詢。
