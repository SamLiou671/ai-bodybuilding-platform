# 05 使用案例與流程

- 階段：Phase 1 需求分析 · 日期：2026-12-31 · 狀態：已確認（2026-12-31）
- 需求編號見[功能需求](03_functional_requirements.md)

## 1. 使用案例圖

```mermaid
flowchart LR
  athlete(["選手"])
  subgraph app["AI 健美管理平台（第一版）"]
    UC1["UC-01 語音記錄"]
    UC2["UC-02 手動記錄"]
    UC3["UC-03 填每日狀態"]
    UC4["UC-04 記錄飲食"]
    UC5["UC-05 新增備忘"]
    UC6["UC-06 處理未完成項目"]
    UC7["UC-07 用月曆查紀錄"]
    UC8["UC-08 看恢復分析"]
    UC9["UC-09 匯入舊資料"]
    UC10["UC-10 匯出與備份"]
    UC11["UC-11 匯入分享文字"]
  end
  stt(["語音轉文字服務"])
  claude(["Claude API"])
  other(["其他 AI App"])
  athlete --> UC1 & UC2 & UC3 & UC4 & UC5 & UC6
  athlete --> UC7 & UC8 & UC9 & UC10 & UC11
  UC1 --> stt
  UC1 --> claude
  UC11 --> claude
  other --> UC11
```

## 2. 使用者故事

| 編號 | 故事 | 對應需求 |
|---|---|---|
| US-01 | 身為選手，我想練完說一句話就記錄，這樣不用在手機上逐欄輸入 | FR-VOICE-01、FR-VOICE-06 |
| US-02 | 身為選手，我想在儲存前看到 AI 填了什麼，這樣聽錯時可以改 | FR-VOICE-05、FR-VOICE-06 |
| US-03 | 身為選手，我想在地下室健身房沒訊號時也能記錄 | FR-TRN-02、FR-VOICE-11 |
| US-04 | 身為選手，我想直接填手錶的睡眠分數，這樣不用另外評分 | FR-REC-02 |
| US-05 | 身為選手，我想看到恢復有沒有跟上訓練，這樣可以和教練討論 | FR-REC-04、FR-REC-05 |
| US-06 | 身為選手，我想記下教練當天的指導，這樣之後找得到 | FR-MEMO-01、FR-MEMO-03 |
| US-07 | 身為選手，我想看到整個月的紀錄，這樣知道哪天漏記 | FR-CAL-01、FR-CAL-02 |
| US-08 | 身為選手，我想在晚上收到還沒記錄的提醒 | FR-REM-01、FR-REM-03 |
| US-09 | 身為選手，我想說「一碗飯」就好，這樣不用每次秤重 | FR-NUT-04 |
| US-10 | 身為選手，我想把舊系統的資料搬過來，這樣趨勢不會中斷 | FR-DATA-01、FR-DATA-02 |
| US-11 | 身為選手，我想備份資料，這樣換手機時不會遺失 | FR-DATA-05、FR-DATA-06 |
| US-12 | 身為選手，我想在身體出現危險症狀時得到提醒 | FR-REC-07 |

## 3. 主要使用案例

### UC-01 語音記錄

- **前提**：已同意音訊上傳、已允許麥克風權限、有網路。
- **正常流程**
  1. 選手按下麥克風，說完後按停止。
  2. App 上傳音訊，取得文字並刪除音檔。
  3. 選手檢查文字，按「解析成欄位」。
  4. App 顯示意圖與預填表單。
  5. 選手確認，App 寫入手機並顯示已儲存。
- **其他情況**

| 情況 | 處理 |
|---|---|
| 沒有網路或服務失敗 | 保留錄音，可重試或改手動 |
| 缺必填欄位 | 標示缺少的欄位，補齊才能儲存 |
| 一段話有多筆 | 拆開顯示，可先存完整的 |
| 說錯或聽錯 | 手動修改或用語音更正 |
| 當天已有相同動作 | 詢問保留兩筆、取代或不儲存 |
| 尚未支援的內容 | 告知並保留文字 |
| 拒絕麥克風權限 | 說明用途，並提供手動輸入 |

- **完成後**：正式資料新增一筆，待確認紀錄標為已確認，音檔已刪除。

### UC-03 填每日狀態

1. 早上從首頁或通知進入，填體重、睡眠、壓力與自覺恢復。
2. App 計算睡眠分數與綜合恢復。
3. 傍晚補填白天精神等選填欄位，更新同一筆紀錄。
4. 若選到警示症狀，立即顯示就醫提醒，並停止調整建議。

### UC-06 處理未完成項目

1. App 依當天紀錄判斷哪些項目還沒完成。
2. 09:00 與 21:00 有未完成項目時通知。
3. 選手選擇去填寫，或按「今天跳過」。
4. 午夜後清空，隔天重新計算。

### UC-09 匯入舊資料

1. 選手從舊系統匯出 JSON 備份，在 App 選擇檔案。
2. App 檢查格式，顯示新增、相同與衝突的筆數。
3. 選手逐筆處理衝突，按確認。
4. App 一次寫入全部資料；任一筆失敗就全部取消。
5. App 顯示結果。選手和舊系統核對筆數後，才停用舊系統。

## 4. 活動圖：語音記錄

```mermaid
flowchart TD
  start(["開始"]) --> perm{"已同意上傳<br/>並允許麥克風？"}
  perm -->|"否"| manual["改用手動輸入"]
  perm -->|"是"| record["錄音，按停止"]
  record --> net{"有網路？"}
  net -->|"否"| keep["保留錄音"]
  keep --> choice{"怎麼處理？"}
  choice -->|"稍後重試"| net
  choice -->|"手動"| manual
  choice -->|"刪除"| fin(["結束"])
  net -->|"是"| stt["轉成文字，刪除音檔"]
  stt --> edit["使用者檢查文字"]
  edit --> parse["AI 判斷意圖與欄位"]
  parse --> support{"有支援？"}
  support -->|"否"| tell["告知並保留文字"] --> fin
  support -->|"是"| valid["程式驗證欄位"]
  valid --> complete{"必填齊全？"}
  complete -->|"否"| fill["標示缺少欄位，使用者補充"] --> valid
  complete -->|"是"| preview["預覽表單"]
  preview --> act{"使用者選擇"}
  act -->|"修改或語音更正"| valid
  act -->|"取消"| fin
  act -->|"確認"| dup{"重複或衝突？"}
  dup -->|"是"| ask["詢問保留、取代或不儲存"]
  ask -->|"不儲存"| fin
  ask -->|"保留或取代"| save
  dup -->|"否"| save["寫入 SQLite"]
  manual --> dup
  save --> fin
```

## 5. 循序圖：語音記錄

```mermaid
sequenceDiagram
  actor U as 選手
  participant A as Android App
  participant D as SQLite
  participant B as FastAPI 後端
  participant S as 語音轉文字服務
  participant C as Claude API
  U->>A: 開始錄音、停止
  A->>D: 建立語音紀錄（recorded）
  A->>B: 上傳音訊
  B->>S: 轉錄，附上動作名稱提示
  S-->>B: 文字
  B-->>A: 文字（後端不保存音訊）
  A->>A: 刪除音檔
  A-->>U: 顯示文字
  U->>A: 修改文字、按解析
  A->>B: 文字與日期
  B->>C: 文字與欄位 Schema
  C-->>B: JSON
  B->>B: 檢查 JSON 格式
  B-->>A: 意圖與欄位
  A->>A: 檢查範圍、必填與單位
  A->>D: 存成待確認紀錄
  A-->>U: 預覽表單
  U->>A: 確認
  A->>D: 同一交易：寫入正式資料，標為已確認
  A-->>U: 已儲存
```

## 6. 循序圖：離線後補轉錄

```mermaid
sequenceDiagram
  actor U as 選手
  participant A as Android App
  participant D as SQLite
  participant B as FastAPI 後端
  U->>A: 錄音、停止
  A--xB: 沒有網路
  A->>D: 保留錄音（待處理）
  A-->>U: 提供稍後重試、手動或刪除
  Note over U,A: 網路恢復後
  U->>A: 按重試
  A->>B: 上傳音訊
  B-->>A: 文字
  A->>A: 刪除音檔
  A-->>U: 顯示文字，接回一般流程
```

第一版由使用者按「重試」，不在背景自動上傳，避免使用者不知道音訊何時送出。「連線後自動轉錄」改列第二版。
