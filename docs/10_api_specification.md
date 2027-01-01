# 10 API 規格

- 階段：Phase 2 系統設計 · 日期：2026-12-31 · 狀態：已確認（2027-01-01），尚未實作
- 完整格式：[`schema/api/openapi.yaml`](../schema/api/openapi.yaml)，範例：[`schema/api/examples/`](../schema/api/examples/)
- 這份說明用途與規則；格式不一致時，以 `openapi.yaml` 為準

## 1. API 清單

| API | 用途 | 呼叫 AI | 需要登入憑證 |
|---|---|---|---|
| `POST /api/v1/voice/transcribe` | 音訊轉文字 | 是 | 是 |
| `POST /api/v1/voice/parse` | 文字轉欄位、語音更正 | 是 | 是 |
| `GET /api/v1/voice/schema/{intent}` | 取得欄位 Schema | 否 | 是 |
| `POST /api/v1/voice/validate` | 檢查一筆紀錄 | 否 | 是 |
| `GET /api/v1/providers` | 可用服務，以及各會收到什麼 | 否 | 是 |
| `GET /api/v1/health` | 服務是否正常 | 否 | 否 |

### 原規格中改在手機完成的 API

| 原規格 | 現在的做法 | 原因 |
|---|---|---|
| `confirm`、`cancel` | 手機直接改 SQLite | 沒有網路也能確認 |
| `correct` | 併入 `parse`，附上目前那一筆 | 都是文字轉欄位 |
| `history`、`export` | 手機查詢與匯出 | 後端沒有保存資料 |

`validate` 在 App 的流程中不會用到，因為手機自己會驗證。保留給測試使用。

## 2. 共通規則

| 項目 | 規則 |
|---|---|
| 傳輸 | 只接受 HTTPS |
| 憑證 | `Authorization: Bearer …`，內容是手機的連線碼，見[安全設計](15_security.md) |
| 對照編號 | 每次請求帶 `X-Request-Id`（UUID），重試時用新的 |
| Schema 版本 | `schema_version` 是 `registry.json` 的版本。後端不支援時回傳 409，請使用者更新 App |
| 未知欄位 | 請求有多餘欄位時回傳 400 |
| 逾時 | 手機等 30 秒；後端等 AI 服務 25 秒，留時間回傳錯誤 |
| 重試 | 手機不自動重試；後端只在 AI 格式錯誤時重試一次 |
| 用量 | 每日上限由後端設定，超過回傳 429 與可再用的時間 |

這些 API 不寫入任何資料，所以重複呼叫不會產生重複紀錄，只會多花一次費用。

## 3. 轉錄

`POST /api/v1/voice/transcribe`（`multipart/form-data`）

| 欄位 | 必填 | 說明 |
|---|---|---|
| `audio` | 是 | 最長 55 秒、最大 5 MB |
| `provider` | 是 | 使用者同意的那一家 |
| `language` | | 預設 `cmn-Hant-TW` |
| `hints` | | 動作與姿勢名稱，最多 500 個。不可放健康資料 |

```json
{
  "text": "今天上斜史密斯臥推六十公斤，十下三組，最後一組 RIR 一。",
  "language": "cmn-Hant-TW",
  "provider": "google_speech",
  "audio_seconds": 8.4
}
```

`text` 是空字串時，代表沒有聽到內容，不是錯誤。

## 4. 解析

`POST /api/v1/voice/parse`

```json
{
  "text": "深蹲第一組一百公斤八下，後兩組九十公斤十下",
  "provider": "claude",
  "local_date": "2026-12-31",
  "timezone": "Asia/Taipei",
  "schema_version": 1
}
```

回傳的 `action` 決定手機怎麼處理：

| `action` | 何時出現 | 手機的處理 |
|---|---|---|
| `create` | 一般解析 | 每筆建立一個待確認紀錄，ID 由手機產生 |
| `update` | 語音更正 | 只套用回傳的欄位 |
| `cancel` | 說「不要儲存」 | 先再問一次，再取消 |
| `none` | 沒有可用內容 | 告知使用者，保留文字 |

`unsupported` 列出尚未支援的段落。一段話可以同時有紀錄與不支援的段落。

完整範例：[單一動作](../schema/api/examples/parse_exercise.json)、[每組不同重量](../schema/api/examples/parse_groups.json)、[多筆混合](../schema/api/examples/parse_mixed.json)、[更正重量](../schema/api/examples/correct_weight.json)、[取消](../schema/api/examples/correct_cancel.json)。

不回傳信心值。AI 自己報的分數不等於正確率，顯示出來容易誤導。資料表的 `confidence` 先留空，等有測試數據再決定是否使用。

## 5. 錯誤

```json
{
  "error": {
    "code": "provider_timeout",
    "message": "AI 服務沒有回應，請稍後再試或改用手動輸入。",
    "retryable": true,
    "request_id": "6f1c0b0e-6a0e-4c39-9a53-0d7a5b0f2c11",
    "retry_after_seconds": null
  }
}
```

| 狀態 | `code` | 可重試 | 手機的處理 |
|---|---|---|---|
| 400 | `invalid_request` | 否 | 程式錯誤，提供手動輸入 |
| 401 | `unauthorized` | 否 | 重新取得憑證 |
| 404 | `unknown_intent` | 否 | 同 400 |
| 409 | `schema_version_unsupported` | 否 | 請使用者更新 App |
| 413 | `audio_too_large` | 否 | 請使用者分段錄音 |
| 415 | `audio_format_unsupported` | 否 | 同 400 |
| 422 | `unprocessable`、`provider_refused` | 否 | 保留文字，提供手動輸入 |
| 429 | `limit_reached` | 之後 | 顯示何時可再用 |
| 502 | `provider_error` | 是 | 顯示重試與手動輸入 |
| 504 | `provider_timeout` | 是 | 同上 |

不論哪一種錯誤，錄音與文字都留在手機。

## 6. 紀錄檔

| 可以記錄 | 不可記錄 |
|---|---|
| 對照編號、時間、API 名稱、狀態碼 | 音訊、轉錄文字、欄位值 |
| 花費時間、服務名稱、音訊秒數 | 選手姓名、體重、症狀 |
| 錯誤代碼、欄位代碼 | AI 服務的原始回應、憑證 |
