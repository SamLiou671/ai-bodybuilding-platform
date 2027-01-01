# 18 部署設計

- 階段：Phase 3 技術設計 · 日期：2027-01-01 · 狀態：草稿，待確認
- 還沒有建立任何雲端服務。以下在 M8 執行，需要花費的步驟會先問你

## 1. 後端

```mermaid
flowchart LR
  dev["合併到 main"] --> ci["GitHub Actions<br/>自動測試"]
  ci --> approve{"你按下核准"}
  approve --> build["建立 Docker 映像"]
  build --> run["Cloud Run"]
  run --> check["檢查 /health"]
  check -->|"失敗"| back["切回上一版"]
```

| 項目 | 選擇 | 原因 |
|---|---|---|
| 平台 | Cloud Run | 沒有請求時不必付執行費用 |
| 地區 | 台灣 `asia-east1` | 離手機近；語音仍會送到 Google 美國區域 |
| 執行個體 | 最少 0、最多 1 | 控制費用；閒置後第一次會比較慢 |
| 逾時 | 30 秒 | 配合手機的等待時間 |
| 金鑰 | Secret Manager | 不放在程式、映像或 GitHub |
| GitHub 登入 Google | Workload Identity Federation | 不必保存長期金鑰檔 |
| 資料庫 | 無 | 後端不保存紀錄 |

閒置後的第一次請求要多久，**未測試**。超過 15 秒的目標時，改成 App 打開錄音畫面就先呼叫 `/health` 喚醒。

## 2. 後端設定值

| 名稱 | 用途 | 存放 |
|---|---|---|
| `ANTHROPIC_API_KEY` | Claude API | Secret Manager |
| `DEVICE_TOKEN_HASHES` | 連線碼的雜湊值，可有多組 | Secret Manager |
| `GOOGLE_CLOUD_PROJECT` | Google 專案 | 環境變數 |
| `SPEECH_REGION` | 預設 `us` | 環境變數 |
| `PARSING_MODEL` | 解析使用的模型 | 環境變數 |
| `DAILY_TRANSCRIBE_LIMIT`、`DAILY_PARSE_LIMIT` | 每日次數 | 環境變數 |

Google 語音服務使用 Cloud Run 的服務帳號登入，不需要 API Key。

## 3. 費用估算

假設每天 10 次語音，每次 15 秒；每次解析約 3,000 個輸入 token、400 個輸出 token。

| 項目 | 每月用量 | 估計（美元） |
|---|---|---|
| Google 轉錄，每分鐘 $0.016 | 75 分鐘 | 約 1.2 |
| Claude Haiku 5.5，輸入 $0.10、輸出 $0.50（每百萬 token） | 300 次 | 約 0.2 |
| 或 Claude Sonnet 5.6，輸入 $2、輸出 $10 | 300 次 | 約 3.0 |
| Cloud Run | 300 到 600 次請求 | 預期在免費額度內 |
| **合計** | | **約 1.4 到 4.2** |

**如果手機內建的語音辨識通過測試，就不需要 Google 轉錄，每月約 0.2 到 3 美元。**

這是估算，不是報價。token 數在 V0 測試後更新。映像儲存、Secret Manager 與網路傳輸可能另有少量費用。

## 4. App 安裝

第一版不上架 Google Play，用 Android Studio 直接安裝到你的手機。

| 事項 | 說明 |
|---|---|
| 簽章金鑰 | 建立後備份到兩個地方，不放 GitHub。遺失後無法更新 App，只能移除重裝 |
| 移除 App | 會刪除全部資料，所以先備份 |
| 版本號 | `主版本.次版本.修正`，例如 `0.3.0` |
| 更新 | 每次更新前先備份，更新後確認筆數 |

Google 從 2027 年起，會在全球逐步要求 App 由通過驗證的開發者登記，才能在一般 Android 手機上安裝。用傳輸線經 Android Studio（ADB）安裝到自己的手機不受影響。之後要給教練或朋友安裝檔時，再申請限量發佈帳號（最多 20 台裝置）。

要上架 Google Play 時，還需要隱私權政策、健康資料聲明，以及改用帳號登入。

## 5. 出問題時

| 情況 | 處理 |
|---|---|
| 後端壞了 | 切回上一版；App 其他功能照常使用 |
| 新版 App 有問題 | 不移除 App，修正後安裝更高的版本號 |
| API Key 外洩 | 立即在供應商後台撤銷，換新的存入 Secret Manager |
| 手機遺失 | 刪除該手機的連線碼雜湊，在新手機還原備份 |

來源：[Cloud Run 價格](https://cloud.google.com/run/pricing)、[Google 轉錄價格](https://cloud.google.com/speech-to-text/pricing)、[Claude 價格](https://platform.claude.com/docs/en/about-claude/pricing)、[Android 開發者驗證](https://developer.android.com/developer-verification/guides/distributor-resources)。2027-01-01 查詢，部署前要再確認一次。
