"""檢查資料庫結構、種子資料和欄位 Schema 是否互相一致。

執行：python -m unittest discover -s schema/tests -v
只用 Python 內建模組，不需要安裝套件。
"""
import csv
import json
import sqlite3
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NOW = "2026-12-31T04:30:00Z"
FIELD_KEYS = {"id", "name", "type", "unit", "required", "min", "max",
              "enum", "default", "column", "description"}


def build_db():
    db = sqlite3.connect(":memory:")
    db.executescript((ROOT / "database" / "001_initial.sql").read_text("utf-8"))
    db.execute("PRAGMA foreign_keys = ON")
    for table in ("muscle_groups", "poses", "exercises"):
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
        sql = ("INSERT INTO daily_checkins (id,athlete_id,checkin_date,sleep_score,created_at,updated_at) "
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
                    self.assertEqual(field["id"], "exercise.sets")
                    continue
                table, column = field["column"].split(".")
                cols = {r[1] for r in self.db.execute(f"PRAGMA table_info({table})")}
                self.assertIn(column, cols, field["column"])


if __name__ == "__main__":
    unittest.main()
