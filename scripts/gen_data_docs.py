"""由 schema/ 產生 docs/08、docs/09，以及 docs/14 的欄位表。

修改資料結構後執行：python scripts/gen_data_docs.py
不要直接編輯產生的部分，下次執行會被蓋掉。只用 Python 內建模組。
"""
import json
import re
import sqlite3
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCHEMA = REPO / "schema"

GROUPS = [
    ("訓練", ["workout_sessions", "exercise_entries", "exercise_sets", "exercises",
              "exercise_secondary_muscles", "muscle_groups"]),
    ("身體", ["body_compositions", "body_measurements", "skinfold_records"]),
    ("恢復與健康", ["daily_checkins", "daily_symptoms", "recovery_metrics", "vital_records",
                    "water_response_records"]),
    ("飲食", ["meals", "meal_items", "foods", "food_portions", "daily_nutrition_totals", "nutrition_targets"]),
    ("Posing、比賽與每週 Check-in", ["poses", "posing_practices", "competitions", "weekly_checkins",
                                     "checkin_photos", "prep_suggestions"]),
    ("備忘錄與提醒", ["memos", "reminder_settings", "reminder_times", "reminder_skips"]),
    ("語音", ["voice_sessions", "voice_transcripts", "voice_parsed_records", "voice_confirmation_logs",
              "provider_preferences"]),
    ("舊資料匯入", ["import_batches", "import_id_map"]),
]

TABLE_NAMES = {
    "athletes": "選手檔案", "muscle_groups": "肌群（10 類）", "exercises": "動作清單",
    "exercise_secondary_muscles": "動作的次要肌群", "poses": "姿勢清單", "workout_sessions": "一次訓練",
    "exercise_entries": "一個動作的紀錄", "exercise_sets": "每一組", "body_compositions": "體組成",
    "body_measurements": "圍度", "skinfold_records": "7 點皮脂", "daily_checkins": "每日狀態",
    "daily_symptoms": "當日症狀", "recovery_metrics": "進階恢復數據", "vital_records": "血壓與血氧",
    "water_response_records": "排水反應", "foods": "食物資料庫", "food_portions": "自訂份量",
    "meals": "一餐", "meal_items": "一餐中的食物", "daily_nutrition_totals": "每日營養總量與飲水",
    "nutrition_targets": "營養目標", "posing_practices": "Posing 練習", "competitions": "比賽",
    "weekly_checkins": "每週 Check-in", "checkin_photos": "體態照片", "prep_suggestions": "備賽建議",
    "memos": "備忘錄", "reminder_settings": "提醒項目設定", "reminder_times": "通知時間",
    "reminder_skips": "今天跳過", "voice_sessions": "一次語音或分享", "voice_transcripts": "轉錄文字",
    "voice_parsed_records": "待確認紀錄", "voice_confirmation_logs": "確認與修改歷史",
    "provider_preferences": "AI 服務偏好", "import_batches": "匯入批次", "import_id_map": "新舊編號對照",
}

UNITS = (("_per_100g", None), ("_kg", "kg"), ("_cm", "cm"), ("_mm", "mm"), ("_pct", "%"), ("_min", "分鐘"),
         ("_ms", "ms"), ("_bpm", "次/分"), ("_mmhg", "mmHg"), ("_ml", "ml"), ("_mg", "mg"),
         ("_hours", "小時"), ("_g", "g"), ("_date", "日期"), ("_at", "UTC 時間"))


def load():
    sql = (SCHEMA / "database" / "001_initial.sql").read_text("utf-8")
    names = json.loads((SCHEMA / "database" / "column_names.json").read_text("utf-8"))
    for path in sorted((SCHEMA / "fields").glob("*.json")):
        for field in json.loads(path.read_text("utf-8")).get("fields", []):
            if field["column"]:
                names.setdefault(field["column"], field["name"])
    db = sqlite3.connect(":memory:")
    db.executescript(sql)
    tables = {}
    for name, body in re.findall(r"CREATE TABLE (\w+) \((.*?)\n\);", sql, re.S):
        checks, comments = {}, {}
        for line in body.splitlines():
            m = re.match(r"\s+(\w+)\s+(TEXT|INTEGER|REAL)\b(.*)", line)
            if not m:
                continue
            code, _, comment = m.group(3).partition("--")
            comments[m.group(1)] = comment.strip()
            if "CHECK (" in code:
                checks[m.group(1)] = describe(code.split("CHECK (", 1)[1].rstrip(" ,")[:-1])
        fks = {r[3]: (r[2], r[4], r[6]) for r in db.execute(f"PRAGMA foreign_key_list({name})")}
        unique = set()
        for index in db.execute(f"PRAGMA index_list({name})").fetchall():
            cols = [r[2] for r in db.execute(f"PRAGMA index_info({index[1]})")]
            if index[2] and index[3] == "u":
                unique.add(tuple(cols))
        columns = []
        for _, col, kind, notnull, default, pk in db.execute(f"PRAGMA table_info({name})"):
            label = names.get(f"{name}.{col}") or names.get(col)
            if not label:
                raise SystemExit(f"缺少欄位說明：{name}.{col}，請補在 schema/database/column_names.json")
            columns.append({"name": col, "type": kind, "required": bool(notnull or pk), "default": default,
                            "pk": bool(pk), "fk": fks.get(col), "label": label,
                            "check": checks.get(col, ""), "comment": comments.get(col, "")})
        tables[name] = {"columns": columns, "unique": sorted(unique)}
    db.close()
    return tables


def describe(expr):
    m = re.fullmatch(r"\w+ BETWEEN (\S+) AND (\S+)", expr)
    if m:
        return f"{m.group(1)}–{m.group(2)}"
    m = re.fullmatch(r"\w+ IN \((.*)\)", expr)
    if m:
        return "、".join(f"`{v.strip().strip(chr(39))}`" for v in m.group(1).split(","))
    m = re.fullmatch(r"\w+ (>=?) (\d+)", expr)
    if m:
        return ("大於 " if m.group(1) == ">" else "至少 ") + m.group(2)
    if "trim" in expr:
        return "不可空白"
    raise SystemExit(f"看不懂的限制：{expr}")


def unit(col):
    if col == "sodium_mg_per_100g":
        return "mg"
    if col == "kcal_per_100g" or col == "kcal":
        return "kcal"
    if col.endswith("_per_100g"):
        return "g"
    return next((u for suffix, u in UNITS if u and col.endswith(suffix)), "")


def erd_block(tables, names, full=True):
    lines = ["```mermaid", "erDiagram"]
    for name in names:
        for col in tables[name]["columns"]:
            if col["fk"]:
                parent = col["fk"][0]
                if full and parent == "athletes" or parent not in names:
                    continue
                left = "||" if col["required"] else "|o"
                one = col["pk"] and sum(c["pk"] for c in tables[name]["columns"]) == 1
                lines.append(f'  {parent} {left}--{"o|" if one else "o{"} {name} : "{col["name"]}"')
    for name in names:
        lines.append(f"  {name} {{")
        for col in tables[name]["columns"]:
            if col["name"] in ("created_at", "updated_at"):
                continue
            key = ", ".join(k for k, on in (("PK", col["pk"]), ("FK", col["fk"])) if on)
            lines.append(f'    {col["type"]} {col["name"]}{" " + key if key else ""}')
        lines.append("  }")
    return "\n".join(lines + ["```"])


def overview(tables):
    """每個區塊一個方框，避免 38 張表畫在同一張圖上看不清楚。"""
    lines = ["```mermaid", "flowchart LR", '  athletes[("athletes<br/>選手檔案")]']
    for i, (title, names) in enumerate(GROUPS):
        body = "<br/>".join(names)
        lines.append(f'  g{i}["<b>{title}</b><br/>{body}"]')
        if any(c["fk"] and c["fk"][0] == "athletes" for n in names for c in tables[n]["columns"]):
            lines.append(f"  athletes --> g{i}")
    return "\n".join(lines + ["```"])


HEADER = "<!-- 由 scripts/gen_data_docs.py 產生，請勿直接編輯 -->\n"


def build_erd(tables):
    out = [HEADER + "# 08 資料庫 ERD", "",
           "- 階段：Phase 2 系統設計 · 狀態：已確認（2027-01-01）",
           "- 來源：[`schema/database/001_initial.sql`](../schema/database/001_initial.sql)，由程式產生",
           f"- 共 {len(tables)} 張資料表，欄位說明見[資料字典](09_data_dictionary.md)", "",
           "## 1. 總覽", "", overview(tables), "",
           "`athletes` 是中心。刪除選手時，箭頭指到的個人紀錄會一起刪除。"
           "動作、姿勢、肌群與食藥署食物是共用的參考資料，不會被刪除。", "",
           "## 2. 設計決定", "",
           "| 決定 | 原因 |", "|---|---|",
           "| 主鍵用 UUID，由手機產生 | 離線也能建立；待確認紀錄與正式紀錄可以用同一個 ID |",
           "| 每日類資料一天一筆（`UNIQUE`） | 早上與傍晚更新同一筆，不會出現兩份當天狀態 |",
           "| 月曆與提醒不建資料表 | 直接查各表日期，避免兩份資料不一致 |",
           "| `meal_items` 保存當時營養素 | 食物資料庫更新後，舊紀錄不變 |",
           "| 欄位對應放在 `schema/fields/`，不建原規格的 `voice_field_mappings` | App 與後端讀同一份檔案，改欄位時不必改資料庫 |",
           "| 原規格的 `voice_provider_configs` 改為 `provider_preferences` | 只存偏好。金鑰與服務設定都在後端 |",
           "| 週期、課表與影片分析的資料表還沒建立 | 屬於 P2、P3，開始做之前用新的 migration 加入 |", "",
           "## 3. 各區塊", "",
           "圖中省略 `athlete_id` 指到選手的線，以及 `created_at`、`updated_at`。"]
    n = 0
    for title, names in GROUPS:
        n += 1
        out += ["", f"### 3.{n} {title}", "", erd_block(tables, names)]
    return "\n".join(out) + "\n"


def build_dictionary(tables):
    out = [HEADER + "# 09 資料字典", "",
           "- 階段：Phase 2 系統設計 · 狀態：已確認（2027-01-01）",
           "- 由 `schema/` 產生。修改資料結構後執行 `python scripts/gen_data_docs.py`", "",
           "## 共通規則", "",
           "| 項目 | 規則 |", "|---|---|",
           "| ID | UUID 文字，由手機產生。參考資料用固定代碼 |",
           "| 日期 | `YYYY-MM-DD`，當地日期 |",
           "| 時間 | ISO 8601 UTC，例如 `2026-12-31T04:30:00Z` |",
           "| 是非 | 0 = 否，1 = 是 |",
           "| 沒有值 | NULL，不用 0 或空字串 |",
           "| 必填 | 指資料庫不允許空白。表單的必填規則在 `schema/fields/`，可能更嚴格 |"]
    for title, names in [("選手", ["athletes"])] + GROUPS:
        out += ["", f"## {title}"]
        for name in names:
            t = tables[name]
            out += ["", f"### `{name}` {TABLE_NAMES[name]}", ""]
            if t["unique"]:
                out += ["不可重複：" + "；".join(" + ".join(f"`{c}`" for c in u) for u in t["unique"]), ""]
            out += ["| 欄位 | 說明 | 型別 | 單位 | 必填 | 限制與備註 |", "|---|---|---|---|---|---|"]
            for c in t["columns"]:
                notes = []
                if c["pk"]:
                    notes.append("主鍵")
                if c["fk"]:
                    action = {"CASCADE": "，一起刪除", "SET NULL": "，刪除時清空"}.get(c["fk"][2], "")
                    notes.append(f"→ `{c['fk'][0]}`{action}")
                if c["check"]:
                    notes.append(c["check"])
                if c["default"] is not None:
                    notes.append(f"預設 `{c['default'].strip(chr(39))}`")
                if c["comment"]:
                    notes.append(c["comment"].replace("|", "／"))
                out.append(f"| `{c['name']}` | {c['label']} | {c['type']} | {unit(c['name'])} | "
                           f"{'是' if c['required'] else ''} | {'；'.join(notes)} |")
    return "\n".join(out) + "\n"


TYPES = {"date": "日期", "datetime": "日期時間", "decimal": "小數", "integer": "整數", "text": "文字",
         "boolean": "是非", "enum": "選項", "enum_list": "多選", "reference": "對應清單"}


def build_mapping():
    """只替換標記之間的欄位表，其他文字保留。"""
    out = []
    registry = json.loads((SCHEMA / "fields" / "registry.json").read_text("utf-8"))
    for item in registry["intents"]:
        if not item["schema"]:
            continue
        schema = json.loads((SCHEMA / "fields" / item["schema"]).read_text("utf-8"))
        out += ["", f"### {schema['name']}（`{schema['intent']}`）", ""]
        if schema["min_optional_fields"]:
            out += [f"選填欄位至少要有 {schema['min_optional_fields']} 個，否則視為不完整。", ""]
        if schema.get("allow_partial"):
            out += ["可以分次填寫。必填欄位沒填齊時仍可儲存，但標示未完成。", ""]
        if schema.get("repeating"):
            out += ["可重複：" + "、".join(f"`{f}`" for f in schema["repeating"]) + "，用 `group` 區分。", ""]
        out += ["| 欄位代碼 | 名稱 | 型別 | 範圍 | 必填 | 寫入 |", "|---|---|---|---|---|---|"]
        for f in schema["fields"]:
            low, high = f["min"], f["max"]
            limit = f"{low}–{high}" if None not in (low, high) else f"至少 {low}" if low is not None else ""
            if isinstance(f["enum"], list):
                limit = f"{len(f['enum'])} 個選項"
            need = "是" if f["required"] else "沒有手錶分數時" if f["required_when"] else ""
            limit = " ".join(x for x in (limit, f["unit"] if f["unit"] not in ("reps", "sets") else "") if x)
            out.append(f"| `{f['id']}` | {f['name']} | {TYPES[f['type']]} | {limit} | {need} | "
                       + (f"`{f['column']}` |" if f["column"] else "換算後不單獨儲存 |"))
    text = (REPO / "docs" / "14_voice_field_mapping.md").read_text("utf-8")
    head, rest = text.split("<!-- BEGIN fields -->")
    tail = rest.split("<!-- END fields -->")[1]
    return head + "<!-- BEGIN fields -->\n" + "\n".join(out).strip() + "\n\n<!-- END fields -->" + tail


def build():
    tables = load()
    listed = [n for _, names in GROUPS for n in names] + ["athletes"]
    if sorted(listed) != sorted(tables):
        raise SystemExit(f"GROUPS 與資料表不一致：{set(listed) ^ set(tables)}")
    return {"08_database_erd.md": build_erd(tables), "09_data_dictionary.md": build_dictionary(tables),
            "14_voice_field_mapping.md": build_mapping()}


if __name__ == "__main__":
    for filename, text in build().items():
        (REPO / "docs" / filename).write_text(text, "utf-8")
        print("已產生", filename)
