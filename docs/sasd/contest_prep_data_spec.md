# 備賽分析資料規格（AI Bodybuilding Performance Platform）

- 版本：v0.3 草稿
- 日期：2026-12-31
- 用途：提供 App 的資料欄位、計算方式、調整判斷規則與安全限制
- 狀態：規則未測試，門檻尚未經教練或醫療專業人員確認

## 0. 標記說明

| 標記 | 意思 |
|---|---|
| 【定案】 | 專案已決定，直接照做 |
| 【研究】 | 有研究出處，見第 9 節 |
| 【暫定】 | 實務經驗或設計建議，數值要做成可調整的設定，不要寫死 |
| 【待確認】 | 資料不足或有衝突，開發前要先決定 |

## 1. 選手與賽事資料

| 欄位 | 型別 | 單位／選項 | 必填 | 說明 |
|---|---|---|---|---|
| athlete_id | string | | 是 | 各模組共用同一個選手資料庫【定案】 |
| sex | enum | male / female | 是 | 決定是否顯示月經週期欄位 |
| height_cm | number | cm | 是 | |
| division | string | 例：Classic Physique | 是 | |
| contest_date | date | YYYY-MM-DD | 否 | 沒有比賽日就視為非備賽期 |
| prep_start_date | date | YYYY-MM-DD | 否 | |
| phase | enum | offseason / prep / peak_week / recovery | 是 | |

## 2. 每日紀錄

| 欄位 | 型別 | 單位／範圍 | 必填 | 說明 |
|---|---|---|---|---|
| date | date | | 是 | |
| morning_weight_kg | number | kg | 是 | 起床、如廁後、空腹測量 |
| watch_sleep_score | number | 0–100 | 否 | 手錶的睡眠品質分數，手動填入，優先使用【定案】；沒測到就留空，不可填 0 |
| watch_model | string | 預設 Redmi Watch 5 Active | 否 | 各品牌計分方式不同，需記錄來源 |
| sleep_self | int | 1–5，1 極差、5 極好 | 沒有手錶分數時必填 | 睡醒後立刻填；有手錶分數時仍建議填，用來比對反差 |
| sleep_hours | number | 小時 | 沒有手錶分數時必填 | 實際睡著的時間；有手錶時照手錶時數填 |
| bed_time / wake_time | datetime | | 否 | 準備入睡與起床的時間，用來算睡眠效率；躺著滑手機不算 |
| daytime_alertness | int | 1–5，5 最清醒 | 否 | 傍晚填，1 = 很想睡、難以專注 |
| stress | int | 1–5，5 壓力最大 | 是 | 使用 1–5 分制，5 = 壓力最大【定案】 |
| self_recovery | int | 1–5，5 恢復最好 | 是 | |
| hunger | int | 1–5，5 最餓 | 否 | |
| energy | int | 1–5，5 精力最好 | 否 | |
| mood | int | 1–5，5 最好 | 否 | |
| digestion | int | 1–5，5 最舒服 | 否 | |
| bloating | boolean | | 否 | 協助判斷體重波動 |
| resting_hr | int | 次／分 | 否 | 起床時測量 |
| bp_before_sys / bp_before_dia | int | mmHg | 否 | 運動或活動前【定案】 |
| bp_after_sys / bp_after_dia | int | mmHg | 否 | 運動或活動後【定案】 |
| steps | int | 步 | 否 | |
| cardio_min | int | 分鐘 | 否 | |
| symptoms | string[] | 見第 7 節 | 否 | 觸發安全警示 |
| notes | string | | 否 | |

## 3. 飲食紀錄

| 欄位 | 型別 | 單位 | 說明 |
|---|---|---|---|
| target_kcal / actual_kcal | number | kcal | 目標與實際分開存 |
| target_protein_g / actual_protein_g | number | g | |
| target_carb_g / actual_carb_g | number | g | |
| target_fat_g / actual_fat_g | number | g | |
| water_ml | number | ml | |
| sodium_mg | number | mg | 選填 |
| day_type | enum | normal / refeed / diet_break | 解讀體重時要納入 |

## 4. 訓練紀錄

| 欄位 | 型別 | 單位 | 說明 |
|---|---|---|---|
| exercise | string | | |
| muscle_group | enum | 見 4.1 | 主要肌群，統計使用 10 大肌群【定案】 |
| secondary_muscle_groups | enum[] | 見 4.1 | 次要肌群，選填【暫定】 |
| muscle_tag | string | 例：上胸、背闊肌 | 只作標籤，不另外統計【定案】 |
| set_no | int | | |
| weight_kg | number | kg | |
| reps | int | 次 | |
| rir | int | 次 | 每個動作記錄一次【定案】 |
| is_key_lift | boolean | | 用來追蹤力量趨勢 |
| planned / completed | boolean | | 計算訓練執行率 |

### 4.1 十大肌群【定案】

代碼為【暫定】命名。

| 編號 | 代碼 | 肌群 | 包含 | 主要功能 | 常見訓練動作 |
|---|---|---|---|---|---|
| 1 | `chest` | 胸肌 | 胸大肌 | 手臂水平內收、前推 | 槓鈴／啞鈴臥推、伏地挺身、夾胸 |
| 2 | `back` | 背肌 | 背闊肌、斜方肌、豎脊肌等 | 手臂下拉、划船、維持脊椎直立 | 引體向上、划船、硬舉 |
| 3 | `shoulders` | 肩部 | 三角肌前／中／後束 | 手臂上舉、外展、向後延伸 | 肩推、側平舉、反向飛鳥 |
| 4 | `biceps` | 肱二頭肌 | 肱二頭肌 | 手肘彎曲、前臂旋後 | 槓鈴／啞鈴彎舉、反手引體向上 |
| 5 | `triceps` | 肱三頭肌 | 肱三頭肌 | 手肘伸直、下壓推舉 | 滑輪下壓、窄距臥推、過頭臂屈伸 |
| 6 | `core` | 腹部核心 | 腹直肌、腹斜肌、腹橫肌 | 軀幹彎曲、旋轉、穩定骨盆與脊椎 | 捲腹、棒式、俄羅斯轉體 |
| 7 | `glutes` | 臀部 | 臀大肌、臀中肌、臀小肌 | 髖關節伸展、外展、穩定骨盆 | 深蹲、硬舉、臀推 |
| 8 | `quads` | 股四頭肌 | 股四頭肌 | 膝關節伸直、輔助髖關節屈曲 | 深蹲、腿推、腿部伸展機 |
| 9 | `hamstrings` | 腿後肌群 | 股二頭肌、半腱肌、半膜肌 | 膝關節彎曲、髖關節伸展 | 羅馬尼亞硬舉、俯臥腿彎舉 |
| 10 | `calves` | 小腿 | 腓腸肌、比目魚肌 | 腳踝蹠屈（墊腳尖）、推進跳躍 | 站姿／坐姿提踵 |

- 「闊背肌」與「背闊肌」是同一塊肌肉，資料庫統一使用「背闊肌」。
- 硬舉同時列在背肌與臀部，深蹲同時列在臀部與股四頭肌。組數只計入主要肌群【定案】，每個動作只能指定一個主要肌群；次要肌群只作紀錄，不計組數。

## 5. 每週 Check-in

| 欄位 | 型別 | 單位 | 說明 |
|---|---|---|---|
| waist_cm | number | cm | 每次量同一位置 |
| other_girths_cm | object | cm | 胸、臂、大腿等，選填 |
| skinfold_sum_mm | number | mm | 選填，固定測量點與測量者 |
| body_fat_pct | number | % | 以 InBody 為準【定案】 |
| skeletal_muscle_kg | number | kg | InBody |
| photos | file[] | | 同光線、角度、距離與時段 |
| photo_poses | enum[] | | 見下方清單 |
| conditioning_score | int | 1–5 | 線條，由教練或自己評分 |
| fullness_score | int | 1–5 | 肌肉飽滿度 |
| symmetry_score | int | 1–5 | 對稱性 |
| lagging_areas | string[] | | 例：下背、臀、腿 |
| menstrual_status | string | | 女性，選填，敏感資料 |
| coach_notes | string | | |

### 動作清單

1. Front Position
2. Quarter Turn Right
3. Quarter Turn Back
4. Quarter Turn Right
5. Front Double Biceps
6. Side Chest
7. Back Double Biceps
8. Side Triceps
9. Vacuum Pose
10. Abdominals and Thighs
11. Classic Pose of Athlete's Choice
12. Lat Spread【定案：新增】

第 2 和第 4 項名稱相同，資料庫請用不同 ID，例如 `quarter_turn_right_1`、`quarter_turn_right_2`。

## 6. 計算與判斷規則

### 6.1 計算指標

| 指標 | 算法 | 備註 |
|---|---|---|
| weight_avg_7d | 最近 7 天晨重平均 | 少於 4 天資料時顯示「資料不足」【暫定】 |
| weight_change_pct | (本週平均 − 上週平均) ÷ 上週平均 × 100 | 負值代表下降 |
| weeks_out | (比賽日 − 今天) ÷ 7 | |
| kcal_adherence | 熱量在目標 ±10% 內的天數 ÷ 有紀錄天數 × 100 | ±10% 為【暫定】 |
| training_adherence | 完成項目 ÷ 計畫項目 × 100 | |
| e1rm | 重量 × (1 + (次數 + RIR) ÷ 30) | Epley 公式加入 RIR 的估算；高次數時誤差較大【暫定】 |
| strength_change_pct | 主要動作本週 e1rm 與前 2 週平均相比 | |
| sleep_score | 見 6.1.1 | 換算後為 1–5，5 最好 |
| recovery_score | (sleep_score + 壓力反向分數 + self_recovery) ÷ 3 | 三項平均【定案】；壓力反向分數 = 6 − stress；缺任一項就不計算 |

舊的 1–10 壓力分數要轉成 1–5【定案】。建議算法為 `ceil(舊分數 / 2)`【暫定】，並保留原始值。

恢復平均分可能蓋過單項低分。sleep_score、壓力反向分數或自評恢復任一項 ≤ 2 時，另外顯示單項警示【暫定】。

#### 6.1.1 睡眠分數

使用順序【定案】，換算公式與權重【暫定】。先算出 0–100 分，再統一換成 1–5 分：

`sleep_score = 1 + 分數 ÷ 25`

| 順序 | 有哪些資料 | 0–100 分的算法 | sleep_source |
|---|---|---|---|
| 1 | 手錶分數 | 直接使用 watch_sleep_score | `watch` |
| 2 | 自評、時數、上床與起床時間 | (時數 × 25 + 效率 × 25 + 自評 × 30) ÷ 80 | `self_full` |
| 3 | 只有自評和時數 | (時數 × 25 + 自評 × 30) ÷ 55 | `self_basic` |
| 4 | 缺自評或時數 | 顯示「資料不足」，不計算 | 無 |

表中的時數、效率、自評都是指換算後的 0–100 得分。

**時數得分**：依下表的點直線內插。3 小時以下為 0 分，12 小時以上為 45 分。

| 時數 | 3 | 4 | 5 | 6 | 7 | 7.5–8.5 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|
| 得分 | 0 | 20 | 40 | 70 | 90 | 100 | 90 | 75 | 60 | 45 |

**效率得分**：睡眠效率 % = 實際睡眠時數 ÷（起床時間 − 上床時間）× 100

- 70% 以上：得分 = 效率
- 低於 70%：得分 = 70 − 2 × (70 − 效率)，最低 0 分
- 超過 100%：時間填錯，請使用者修正

**自評得分**：`(sleep_self − 1) × 25`，1 到 5 分對應 0、25、50、75、100。

**白天精神**不放進 sleep_score，因為傍晚才能填，早上還算不出來，也會和 self_recovery 部分重疊。另外算一個選填的全日回顧分數，只供看趨勢，不影響恢復分數：

`sleep_review = 時數 × 0.25 + 效率 × 0.25 + 自評 × 0.30 + 白天精神 × 0.20`

白天精神得分 = `(daytime_alertness − 1) × 25`。四項缺任一項就不計算。

計算範例：

- 手錶 75 分：1 + 75 ÷ 25 = 4.0
- 睡 6.5 小時（80）、效率 85%（85）、自評 3（50）：(2000 + 2125 + 1500) ÷ 80 = 70.3，sleep_score = 3.8
- 只有 6.5 小時（80）、自評 3（50）：(2000 + 1500) ÷ 55 = 63.6，sleep_score = 3.5
- sleep_score 4.0、stress 4、self_recovery 3：(4 + 2 + 3) ÷ 3 = 3.0

sleep_score 存完整數值，畫面顯示到小數一位。

**反差提示**【暫定】：

| 條件 | 顯示 |
|---|---|
| 時數 ≥ 7，但 sleep_self ≤ 2 或 daytime_alertness ≤ 2 | 時數足夠但感受不佳，建議留意睡眠中斷、打呼或壓力 |
| 近 7 天平均時數 < 7，但自評平均 ≥ 4 | 感受不錯但時數偏少，建議留意長期睡眠不足 |
| 手錶 ≥ 80 但 sleep_self ≤ 2，或手錶 ≤ 50 但 sleep_self ≥ 4 | 手錶與感受不一致，請確認手錶紀錄是否正確 |

不同來源的分數不完全等值，趨勢圖要標示 sleep_source；更換手錶時也要標示。分數只供自我追蹤，不是診斷。

**PSQI**：不用來計算每日分數。PSQI 評估的是過去一個月，總分 0–21，分數越高越差，超過 5 分代表睡眠品質不佳。量表著作權屬匹茲堡大學，免費使用限非商業研究與教育用途【研究 5】。App 若要內建題目，須先取得授權。

### 6.2 減重速度參考

| 每週體重變化 | 顯示 | 依據 |
|---|---|---|
| 下降 0–0.5% | 較保守，有利保留瘦體重 | 【研究 1】 |
| 下降超過 0.5–1.0% | 可接受，需留意力量與恢復 | 【暫定】 |
| 下降超過 1.0% | 偏快，提醒檢查 | 【暫定】；每週 1.4% 組的減脂成效低於 0.7% 組【研究 2】 |

只適用於 `phase = prep`。Peak Week、refeed 和 diet break 期間不要套用。

### 6.3 判斷順序

由上往下檢查，符合就停止：

| 順序 | 條件 | App 建議 |
|---|---|---|
| 1 | 出現第 7 節的警示症狀 | 停止調整建議，顯示就醫提醒 |
| 2 | 資料不足 | 請使用者補資料，不給調整建議 |
| 3 | 飲食或訓練執行率 < 85% | 先改善執行，不改計畫 |
| 4 | recovery_score ≤ 2.5，且力量下降 ≥ 5% | 考慮降低訓練量，或安排 refeed / diet break |
| 5 | 體重下降 > 1.0%，且力量下降 | 考慮增加熱量或減少有氧 |
| 6 | 體重停滯，但照片或腰圍進步 | 維持計畫 |
| 7 | 體重、腰圍、照片連續 2 週停滯，且恢復良好 | 小幅減碳水或脂肪，或小幅增加有氧／步數 |
| 8 | 進度超前 | 考慮放慢赤字 |
| 9 | 其他 | 維持計畫，下週再看 |

以上門檻皆為【暫定】。「停滯」暫定為每週變化在 ±0.2% 內，「恢復良好」暫定為 recovery_score ≥ 3.5。

### 6.4 輸出原則

- 一次只建議改一到兩項。
- 不因單日體重給出調整建議。
- 每則建議都要列出觸發的數據與規則編號。
- 用「建議考慮」，不要用「必須」；最後由選手或教練決定。
- InBody 受水分和碳水影響，只看長期趨勢，不用單次數值觸發調整。

### 6.5 輸出範例

```json
{
  "week_of": "2026-12-28",
  "weeks_out": 10,
  "metrics": {
    "weight_change_pct": -1.2,
    "strength_change_pct": -3.0,
    "recovery_score": 3.0,
    "kcal_adherence": 100,
    "training_adherence": 95
  },
  "rule_id": 5,
  "suggestion": "體重下降偏快且力量下滑，建議考慮增加熱量或減少有氧。",
  "needs_coach_review": true,
  "safety_alert": false
}
```

數值為虛構範例。

## 7. 安全限制

### 警示症狀

`fainting`（昏倒）、`chest_pain`（胸痛）、`palpitations`（心悸）、`severe_dizziness`（嚴重頭暈）、`confusion`（意識混亂）、`breathing_difficulty`（呼吸困難）

出現任一項時，停止所有減熱量、加有氧和 Peak Week 建議，並顯示：

> 請停止訓練並立即就醫。如果症狀嚴重，請撥打 119。

### App 不應提供

- 斷水、大幅操控鈉或鉀的指示
- 利尿劑、荷爾蒙或其他藥物的使用與劑量
- 疾病診斷，或用血壓、心率、抽血結果自行下結論

靜止心率或血壓明顯偏離個人平常值時，建議諮詢醫師。警示門檻【待確認】，應由醫療專業人員決定。

### 隱私

體態照片、月經、血壓、症狀與抽血資料屬敏感資料，應加密、限制存取，並可由使用者刪除。語音原始檔在轉成文字後刪除【定案】。

## 8. 待確認事項

1. 第 6 節所有【暫定】門檻與睡眠權重，建議累積 2–4 週資料後再檢討。
2. 照片評分由自己、教練還是 AI 執行。
3. 血壓與靜止心率的警示門檻。
4. App 是否公開或商用；如果會，且要內建 PSQI，需先洽詢授權。

## 9. 研究來源

本文件引用的是搜尋結果中的摘要與節錄，尚未逐篇核對全文。

1. 體態選手備賽與恢復回顧：競賽期每週減重 ≤0.5% 較有利於保留瘦體重。https://pmc.ncbi.nlm.nih.gov/articles/PMC7052702
2. Helms 等人，2014：引用的運動員研究中，每週減重 0.7% 組脂肪減少 31%，1.4% 組減少 21%；熱量需隨體重下降與代謝適應調整。https://pmc.ncbi.nlm.nih.gov/articles/PMC4033492
3. Ritson 等人，2024：單一選手 18 週備賽個案，靜止能量消耗下降 519 kcal，相對深蹲 1RM 下降 5.4%。不可當作通用門檻。https://pmc.ncbi.nlm.nih.gov/articles/PMC11601077
4. Escalante 等人，2021：Peak Week 常見做法的效果與安全性研究不足。https://pmc.ncbi.nlm.nih.gov/articles/PMC8201693
5. 匹茲堡大學睡眠研究中心，PSQI 說明與使用條件。https://www.sleep.pitt.edu/psqi 、https://www.sleep.pitt.edu/instruments
