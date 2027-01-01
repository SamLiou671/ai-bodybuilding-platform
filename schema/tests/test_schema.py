"""檢查資料庫結構、種子資料和欄位 Schema 是否互相一致。

執行：python -m unittest discover -s schema/tests -v
只用 Python 內建模組，不需要安裝套件。
"""
import csv
import json
import sqlite3
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "reference"))
import calculations  # noqa: E402

NOW = "2026-12-31T04:30:00Z"
FIELD_KEYS = {"id", "name", "type", "unit", "required", "min", "max",
              "enum", "default", "column", "required_when", "description"}


def build_db():
    db = sqlite3.connect(":memory:")
    db.executescript((ROOT / "database" / "001_initial.sql").read_text("utf-8"))
    db.execute("PRAGMA foreign_keys = ON")
    for table in ("muscle_groups", "poses", "exercises", "exercise_secondary_muscles"):
        with open(ROOT / "seed" / f"{table}.csv", encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                row = {k: (v or None) for k, v in row.items()}
                cols = ",".join(row)
                marks = ",".join("?" * len(row))
                db.execute(f"INSERT INTO {table} ({cols}) VALUES ({marks})", list(row.values()))
    db.execute("INSERT INTO athletes (id,name,created_at,updated_at) VALUES ('a1','測試選手',?,?)", (NOW, NOW))
    return db


def load_intents():
    return {p.stem: json.loads(p.read_text("utf-8"))
            for p in (ROOT / "fields").glob("*.json") if p.stem != "registry"}


class DatabaseTest(unittest.TestCase):
    def setUp(self):
        self.db = build_db()
        self.addCleanup(self.db.close)

    def columns(self, table):
        return {r[1] for r in self.db.execute(f"PRAGMA table_info({table})")}

    def add_session(self, sid="s1"):
        self.db.execute("INSERT INTO workout_sessions (id,athlete_id,session_date,created_at,updated_at) "
                        "VALUES (?,'a1','2026-12-31',?,?)", (sid, NOW, NOW))

    def add_entry(self, eid, rir=2):
        self.db.execute("INSERT INTO exercise_entries (id,session_id,exercise_id,rir,created_at,updated_at) "
                        "VALUES (?,'s1','barbell_squat',?,?,?)", (eid, rir, NOW, NOW))

    def test_seed_counts(self):
        for table, n in (("muscle_groups", 10), ("poses", 14), ("exercises", 35)):
            self.assertEqual(self.db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0], n)

    def test_foreign_keys_are_valid(self):
        self.assertEqual(self.db.execute("PRAGMA foreign_key_check").fetchall(), [])

    def test_rir_is_per_exercise(self):
        self.assertIn("rir", self.columns("exercise_entries"))
        self.assertNotIn("rir", self.columns("exercise_sets"))

    def test_confirming_twice_is_rejected(self):
        """正式紀錄沿用待確認 ID，所以第二次寫入會失敗。"""
        self.add_session()
        self.add_entry("pending-1")
        with self.assertRaises(sqlite3.IntegrityError):
            self.add_entry("pending-1")

    def test_one_checkin_per_day(self):
        sql = ("INSERT INTO daily_checkins (id,athlete_id,checkin_date,stress,created_at,updated_at) "
               "VALUES (?,'a1','2026-12-31',4,?,?)")
        self.db.execute(sql, ("c1", NOW, NOW))
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute(sql, ("c2", NOW, NOW))

    def test_out_of_range_is_rejected(self):
        self.add_session()
        with self.assertRaises(sqlite3.IntegrityError):
            self.add_entry("e1", rir=11)

    def test_deleting_athlete_removes_all_personal_data(self):
        self.add_session()
        self.add_entry("e1")
        self.db.execute("INSERT INTO exercise_sets (id,entry_id,set_number,weight_kg,reps) VALUES ('x1','e1',1,90,15)")
        self.db.execute("DELETE FROM athletes WHERE id='a1'")
        for table in ("workout_sessions", "exercise_entries", "exercise_sets"):
            self.assertEqual(self.db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0], 0)

    def test_memos_allow_many_per_day_but_not_empty(self):
        sql = ("INSERT INTO memos (id,athlete_id,memo_date,body,input_mode,created_at,updated_at) "
               "VALUES (?,'a1','2026-12-31',?,'voice',?,?)")
        self.db.execute(sql, ("m1", "肩胛先下沉再拉", NOW, NOW))
        self.db.execute(sql, ("m2", "碳水放在練腿日", NOW, NOW))
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute(sql, ("m3", "  ", NOW, NOW))

    def test_watch_score_missing_is_null_not_zero(self):
        self.db.execute("INSERT INTO daily_checkins (id,athlete_id,checkin_date,created_at,updated_at) "
                        "VALUES ('c1','a1','2026-12-31',?,?)", (NOW, NOW))
        self.assertIsNone(self.db.execute("SELECT watch_sleep_score FROM daily_checkins").fetchone()[0])

    def test_secondary_muscle_differs_from_primary(self):
        rows = self.db.execute("SELECT e.id FROM exercises e JOIN exercise_secondary_muscles s "
                               "ON s.exercise_id = e.id AND s.muscle_group_code = e.muscle_group_code").fetchall()
        self.assertEqual(rows, [])

    def test_no_secret_columns(self):
        for (table,) in self.db.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall():
            for col in self.columns(table):
                self.assertFalse(any(w in col for w in ("api_key", "secret", "password", "token")), f"{table}.{col}")


class FieldSchemaTest(unittest.TestCase):
    def setUp(self):
        self.db = build_db()
        self.addCleanup(self.db.close)
        self.intents = load_intents()

    def test_registry_matches_files(self):
        registry = json.loads((ROOT / "fields" / "registry.json").read_text("utf-8"))
        listed = {i["schema"].removesuffix(".json") for i in registry["intents"] if i["schema"]}
        self.assertEqual(listed, set(self.intents))

    def test_fields_are_complete_and_unique(self):
        seen = set()
        for name, schema in self.intents.items():
            self.assertEqual(schema["intent"], name)
            for field in schema["fields"]:
                self.assertEqual(set(field), FIELD_KEYS, field["id"])
                self.assertNotIn(field["id"], seen)
                seen.add(field["id"])

    def test_every_column_exists(self):
        for schema in self.intents.values():
            for field in schema["fields"]:
                if field["column"] is None:
                    self.assertIn(field["id"], ("exercise.sets", "nutrition.portion_count", "nutrition.portion_label"))
                    continue
                table, column = field["column"].split(".")
                cols = {r[1] for r in self.db.execute(f"PRAGMA table_info({table})")}
                self.assertIn(column, cols, field["column"])


    def test_repeating_fields_exist(self):
        for schema in self.intents.values():
            ids = {f["id"] for f in schema["fields"]}
            self.assertLessEqual(set(schema.get("repeating", [])), ids)


class ConfirmTest(unittest.TestCase):
    def test_second_confirm_changes_nothing_even_when_updating_a_daily_row(self):
        """每日狀態會更新既有的列，主鍵擋不住重複確認，要靠狀態判斷。"""
        db = build_db()
        self.addCleanup(db.close)
        db.execute("INSERT INTO voice_sessions (id,athlete_id,input_mode,status,started_at) "
                   "VALUES ('v1','a1','after_recording','awaiting_confirmation',?)", (NOW,))
        db.execute("INSERT INTO voice_parsed_records (id,session_id,intent,schema_version,parsed_json,"
                   "validation_status,created_at) VALUES ('p1','v1','daily_checkin',1,'{}','valid',?)", (NOW,))
        sql = ("UPDATE voice_parsed_records SET confirmation_status='confirmed', resolved_at=? "
               "WHERE id='p1' AND confirmation_status='pending'")
        self.assertEqual(db.execute(sql, (NOW,)).rowcount, 1)
        self.assertEqual(db.execute(sql, (NOW,)).rowcount, 0)


class ApiExampleTest(unittest.TestCase):
    """範例裡的意圖、欄位、動作代碼與原話都要對得上。"""

    def setUp(self):
        self.intents = load_intents()
        with open(ROOT / "seed" / "exercises.csv", encoding="utf-8", newline="") as f:
            self.exercises = {r["id"] for r in csv.DictReader(f)}
        self.examples = [json.loads(p.read_text("utf-8")) for p in (ROOT / "api" / "examples").glob("*.json")]
        self.assertTrue(self.examples)

    def test_openapi_lists_the_same_intents(self):
        text = (ROOT / "api" / "openapi.yaml").read_text("utf-8")
        block = text.split("    Intent:\n")[1].split("    Transcript:")[0]
        self.assertEqual({x.strip()[2:] for x in block.splitlines() if x.strip().startswith("- ")}, set(self.intents))

    def test_examples_match_field_schema(self):
        for example in self.examples:
            for record in example["response"]["records"]:
                self.assertIn(record["source_text"], example["request"]["text"])
                schema = self.intents[record["intent"]]
                fields = {f["id"]: f for f in schema["fields"]}
                for item in record["fields"]:
                    self.assertIn(item["field"], fields)
                    if item["group"] > 1:
                        self.assertIn(item["field"], schema.get("repeating", []))
                    if item["field"] == "exercise.name":
                        self.assertIn(item["value"], self.exercises)


class VoiceSentenceTest(unittest.TestCase):
    def test_expected_answers_match_schema(self):
        intents = load_intents()
        with open(ROOT / "testdata" / "voice_sentences.csv", encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 50)
        self.assertEqual(len({r["sentence"] for r in rows}), 50)
        fields = {f["id"]: (f, name) for name, s in intents.items() for f in s["fields"]}
        refs = {}
        for name, key in (("exercises", "id"), ("poses", "code")):
            with open(ROOT / "seed" / f"{name}.csv", encoding="utf-8", newline="") as f:
                refs[name] = {r[key] for r in csv.DictReader(f)}
        for row in rows:
            for record in filter(None, row["expected_fields"].split(" | ")):
                for pair in record.split("; "):
                    key, value = pair.split("=", 1)
                    field, intent = fields[key.split("@")[0]]
                    if row["intent"] != "correction":
                        self.assertIn(intent, row["intent"].split("+"), row["sentence"])
                    if isinstance(field["enum"], list):
                        self.assertIn(value, field["enum"], row["sentence"])
                    if field["id"] == "exercise.name":
                        self.assertIn(value, refs["exercises"])
                    if field["id"] == "posing.pose":
                        self.assertIn(value, refs["poses"])


class CalculationTest(unittest.TestCase):
    cases = json.loads((ROOT / "reference" / "cases.json").read_text("utf-8"))

    def check(self, actual, expected):
        if expected is None:
            self.assertIsNone(actual)
        else:
            self.assertAlmostEqual(actual, expected, places=3)

    def test_sleep_score(self):
        for case in self.cases["sleep_score"]:
            score, source = calculations.sleep_score(**case["in"])
            self.check(score, case["out"])
            self.assertEqual(source, case["source"])

    def test_other_formulas(self):
        for name in ("recovery_score", "legacy_stress", "e1rm", "weight_change_pct"):
            for case in self.cases[name]:
                with self.subTest(name=name, case=case):
                    self.check(getattr(calculations, name)(*case["in"]), case["out"])

    def test_sleep_hours_curve(self):
        for hours, points in ((2, 0), (3, 0), (6.5, 80), (7.5, 100), (8.5, 100), (12, 45), (14, 45)):
            self.assertAlmostEqual(calculations.hours_points(hours), points)

    def test_sleep_longer_than_time_in_bed_is_rejected(self):
        with self.assertRaises(ValueError):
            calculations.sleep_score(self_rating=3, hours=8, in_bed_hours=7)


class ReminderTest(unittest.TestCase):
    def test_items_point_to_real_columns(self):
        db = build_db()
        self.addCleanup(db.close)
        items = json.loads((ROOT / "rules" / "reminders.json").read_text("utf-8"))["items"]
        self.assertEqual(len({i["code"] for i in items}), len(items))
        for item in items:
            cols = {r[1] for r in db.execute(f"PRAGMA table_info({item['table']})")}
            self.assertIn(item["date_column"], cols, item["code"])
            self.assertIn(item["slot"], ("morning", "evening"))

    def test_same_item_cannot_be_skipped_twice_a_day(self):
        db = build_db()
        self.addCleanup(db.close)
        sql = "INSERT INTO reminder_skips VALUES ('a1','2026-12-31','workout',?)"
        db.execute(sql, (NOW,))
        with self.assertRaises(sqlite3.IntegrityError):
            db.execute(sql, (NOW,))


class RuleTest(unittest.TestCase):
    def test_rules_are_ordered_and_safety_is_first(self):
        rules = json.loads((ROOT / "rules" / "prep_rules.json").read_text("utf-8"))["rules"]
        self.assertEqual([x["id"] for x in rules], list(range(1, 10)))
        self.assertEqual([x["id"] for x in rules if x["safety_alert"]], [1])
        self.assertEqual([x["id"] for x in rules if x.get("enabled") is False], [8])


if __name__ == "__main__":
    unittest.main()
