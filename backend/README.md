# backend

FastAPI 後端，部署到 Cloud Run。目前只有資料夾，還沒有程式碼。

只做兩件事：保管 API Key，以及轉接語音轉文字和 AI 解析。**不保存正式資料，也不保存音訊。**

| API（草案） | 用途 |
|---|---|
| `POST /api/v1/voice/transcribe` | 音訊轉文字，完成後刪除音訊 |
| `POST /api/v1/voice/parse` | 文字轉欄位；語音更正也用這個，附上待確認的那一筆 |
| `GET /api/v1/voice/schema/{intent}` | 回傳 `/schema/fields/{intent}.json` |
| `POST /api/v1/voice/validate` | 檢查 JSON 是否符合 Schema |

規格中的 `confirm`、`cancel`、`correct`、`history`、`export` 改在手機上完成，這樣沒有網路也能確認儲存（2026-12-31 決定）。
