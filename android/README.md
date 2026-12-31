# android

Android App（Kotlin、Jetpack Compose、Room），最低支援 Android 9（API 28）。目前只有資料夾，還沒有程式碼。

| 資料夾 | 負責 |
|---|---|
| `app` | 進入點、導覽、首頁 |
| `core` | 共用 UI、日期、單位、UUID |
| `database` | Room、DAO、migration。欄位以 `/schema/database` 為準 |
| `voice` | 錄音、呼叫後端、欄位對應、預覽與確認 |
| `body` | 體組成、圍度、皮脂 |
| `workout` | 訓練紀錄，之後加入動作分析 |
| `recovery` | 每日狀態、恢復分析、血壓血氧、排水 |
| `nutrition` | 飲食紀錄、食物資料庫 |
| `posing` | Posing 紀錄，之後加入影片分析 |
| `periodization` | 週期、課表、比賽、每週 Check-in、備賽分析 |
| `memo` | 備忘錄 |
| `reminder` | 當天未完成清單與本機通知 |
| `calendar` | 月曆、單日紀錄；只讀取，不存資料 |
| `import_export` | 舊資料匯入、CSV 匯出 |

功能模組之間不互相呼叫，共用資料一律經過 `database`。
