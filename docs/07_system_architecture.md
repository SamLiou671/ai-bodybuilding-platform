# 07 系統架構

- 階段：Phase 2 系統設計 · 日期：2026-12-31 · 狀態：已確認（2027-01-01）
- 這份只決定「怎麼分工」。函式庫、登入方式與加密方式見[技術設計](19_technical_design.md)與[安全設計](15_security.md)

## 1. 整體架構

```mermaid
flowchart LR
  subgraph phone["Android 手機：正式資料都在這裡"]
    ui["畫面<br/>Jetpack Compose"]
    feature["功能模組<br/>訓練、身體、恢復、飲食、備忘…"]
    voice["語音模組<br/>錄音、對應、驗證、確認"]
    db[("SQLite<br/>Room")]
    files["App 私有目錄<br/>暫存音檔、照片"]
    ui --> feature
    ui --> voice
    feature --> db
    voice --> db
    voice --> files
  end
  subgraph backend["FastAPI 後端：不保存內容"]
    api["API 與用量限制"]
    service["轉錄服務、解析服務"]
    adapter["Provider Adapter"]
    api --> service --> adapter
  end
  voice <-->|"HTTPS"| api
  adapter <--> stt["語音轉文字<br/>Google（候選，未測試）"]
  adapter <--> llm["文字轉欄位<br/>Claude API"]
  share["其他 AI App"] -->|"分享文字"| voice
```

| 部分 | 負責 | 不負責 |
|---|---|---|
| 手機 | 保存資料、計算、驗證、確認、提醒、匯出、備份 | 保管 API Key |
| 後端 | 保管 API Key、轉接 AI、限制用量 | 保存紀錄、決定能不能存 |
| AI 服務 | 聽寫、把文字分到欄位 | 計算營養素、判斷健康狀況、寫入資料 |

後端停機時，只有轉錄與 AI 解析不能用，其他功能照常。

## 2. Android 分層

```mermaid
flowchart TB
  screen["Screen<br/>只負責顯示"] --> vm["ViewModel<br/>畫面狀態"]
  vm --> uc["Use Case<br/>規則與計算"]
  uc --> repo["Repository<br/>讀寫與交易"]
  repo --> dao["Room DAO"]
  dao --> sqlite[("SQLite")]
```

1. Screen 不直接讀資料庫。
2. 計算放在 Use Case，不放在畫面，才能用 `schema/reference/cases.json` 測試。
3. 一次儲存會動到多張表時，Repository 用同一個交易完成，不是全有就是全無。

## 3. 模組相依

```mermaid
flowchart TB
  app["app"] --> features["body、workout、recovery、nutrition<br/>posing、memo、reminder<br/>calendar、import_export"]
  app --> voice["voice"]
  features --> database["database"]
  voice --> database
  features --> core["core"]
  voice --> core
  database --> core
```

- 功能模組之間沒有箭頭，這是刻意的。要看別人的資料，就向 `database` 查詢。
- `voice` 不認識各個功能。它依欄位 Schema 寫入 `database`，新增一種紀錄時不必改 `voice` 的流程。
- 從一個功能跳到另一個功能的畫面，由 `app` 的導覽負責。

## 4. 類別圖：語音模組

```mermaid
classDiagram
  class RecordingManager {
    +start()
    +stop() AudioFile
    +cancel()
  }
  class VoiceGateway {
    <<interface>>
    +transcribe(audio) Transcript
    +parse(text, context) ParseResult
  }
  class FieldMappingEngine {
    +map(ParseResult) List~PendingRecord~
  }
  class ValidationEngine {
    +validate(PendingRecord) ValidationResult
  }
  class ConfirmationManager {
    +confirm(id)
    +cancel(id)
    +applyCorrection(id, changes)
  }
  class RecordWriter {
    <<interface>>
    +findConflict(PendingRecord) Conflict
    +write(PendingRecord)
  }
  class PendingRecord {
    +id
    +intent
    +fields
    +missingFields
    +status
  }
  RecordingManager --> VoiceGateway : 音檔
  VoiceGateway --> FieldMappingEngine : 解析結果
  FieldMappingEngine --> PendingRecord : 建立
  ConfirmationManager --> ValidationEngine : 先驗證
  ConfirmationManager --> RecordWriter : 再寫入
  ConfirmationManager --> PendingRecord : 改狀態
```

每種意圖各有一個 `RecordWriter`，負責把欄位寫進對的資料表。

## 5. 類別圖：後端 Provider Adapter

```mermaid
classDiagram
  class TranscriptionProvider {
    <<interface>>
    +name
    +max_seconds
    +transcribe(audio, language, hints) Transcript
  }
  class ParsingProvider {
    <<interface>>
    +name
    +parse(text, schema, context) RawResult
  }
  class ProviderRegistry {
    +get_transcription(name)
    +get_parsing(name)
    +capabilities()
  }
  class GoogleSpeechAdapter
  class ClaudeAdapter
  class FakeAdapter
  TranscriptionProvider <|.. GoogleSpeechAdapter
  ParsingProvider <|.. ClaudeAdapter
  TranscriptionProvider <|.. FakeAdapter
  ParsingProvider <|.. FakeAdapter
  ProviderRegistry --> TranscriptionProvider
  ProviderRegistry --> ParsingProvider
```

- 原規格是一個 `VoiceAssistantProvider`。這裡拆成轉錄與解析兩個介面，因為 Claude 只做解析、Google 只做轉錄。
- 供應商名稱、模型與區域放在後端設定，不寫死在程式。
- `FakeAdapter` 回傳固定結果，沒有網路或金鑰也能測試。
- Meta Muse 第一版走分享文字，不經過 Adapter。

## 6. 狀態圖

### 一次語音（`voice_sessions.status`）

```mermaid
stateDiagram-v2
  [*] --> recorded: 停止錄音
  [*] --> transcribed: 收到分享文字
  recorded --> transcribing: 上傳
  transcribing --> transcribed: 成功，刪除音檔
  transcribing --> failed: 逾時或失敗
  failed --> transcribing: 按重試
  transcribed --> parsing: 按解析
  parsing --> awaiting_confirmation: 有可用紀錄
  parsing --> transcribed: 失敗或不支援，保留文字
  awaiting_confirmation --> completed: 全部處理完，至少存一筆
  awaiting_confirmation --> cancelled: 全部取消
  recorded --> cancelled: 刪除錄音
  failed --> cancelled: 刪除錄音
  completed --> [*]
  cancelled --> [*]
```

App 在 `transcribing` 或 `parsing` 途中被關閉時，下次開啟要改回上一個狀態，讓使用者重試。

### 一筆待確認紀錄（`voice_parsed_records`）

```mermaid
stateDiagram-v2
  [*] --> incomplete: 缺必填
  [*] --> valid: 必填齊全
  incomplete --> valid: 補齊
  valid --> incomplete: 清空必填
  valid --> confirmed: 確認並寫入
  incomplete --> confirmed: 每日狀態可先存
  valid --> cancelled: 取消
  incomplete --> cancelled: 取消
  confirmed --> [*]
  cancelled --> [*]
```

已確認的紀錄不能再改。要修改時，到正式紀錄的畫面修改。

## 7. 部署

```mermaid
flowchart LR
  apk["Android App"] -->|"HTTPS"| run["Cloud Run<br/>FastAPI"]
  run --> secret["Secret Manager<br/>API Key"]
  run --> google["Google Speech-to-Text"]
  run --> claude["Claude API"]
  github["GitHub"] -->|"測試通過後部署"| run
```

後端沒有資料庫，所以重新部署不會影響任何紀錄。細節見[部署設計](18_deployment.md)。

## 8. 這個階段新發現的限制

| 發現 | 影響 | 設計 |
|---|---|---|
| Google 的即時轉錄適合 1 分鐘以內的音訊 | 太長的錄音會失敗 | 單次錄音最長 55 秒，剩 10 秒時提示 |
| Chirp 3 的台灣中文，在官方清單查到 `us` 與 `eu` 兩個區域 | 音訊會送到國外處理 | 同意畫面寫明；測試時選 `us` |
| Claude 的 Schema 不支援最小值與最大值 | 不能靠 AI 擋掉 5000 kg | 範圍由手機檢查 |
| AI 可能因拒答或長度上限而回傳不完整 | 不能直接解析 | 後端先檢查停止原因，再檢查格式 |

來源：[Chirp 3](https://docs.cloud.google.com/speech-to-text/docs/models/chirp-3)、[Google 語言清單](https://docs.cloud.google.com/speech-to-text/docs/speech-to-text-supported-languages)、[Claude Schema 規則](https://platform.claude.com/docs/en/build-with-claude/structured-outputs/schema-rules)、[Claude 結構化輸出](https://platform.claude.com/docs/en/build-with-claude/structured-outputs)。2026-12-31 查詢，實際行為未測試。
