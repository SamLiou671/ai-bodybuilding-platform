"""檢查文件的編號、畫面代號與資料表名稱是否對得上。"""
import csv
import re
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
DOCS = REPO / "docs"
sys.path.insert(0, str(REPO / "scripts"))
import gen_data_docs  # noqa: E402


def read(name):
    return (DOCS / name).read_text("utf-8")


class DocsTest(unittest.TestCase):
    def setUp(self):
        sql = (REPO / "schema" / "database" / "001_initial.sql").read_text("utf-8")
        self.tables = set(re.findall(r"CREATE TABLE (\w+)", sql))
        with open(DOCS / "screens.csv", encoding="utf-8", newline="") as f:
            self.screens = {r["code"]: r for r in csv.DictReader(f)}
        self.rows = []
        for line in read("03_functional_requirements.md").splitlines():
            cells = [c.strip() for c in line.strip("|").split("|")]
            if cells[0].startswith("FR-"):
                self.rows.append(cells)

    def test_ids_are_unique(self):
        ids = [r[0] for r in self.rows]
        ids += re.findall(r"^\| (NFR-\w+-\d+)", read("04_non_functional_requirements.md"), re.M)
        self.assertEqual(len(ids), len(set(ids)))

    def test_every_screen_has_a_requirement(self):
        used = {s for r in self.rows for s in re.findall(r"\b[A-G]\d+\b", r[3])}
        self.assertEqual(used, set(self.screens))

    def test_first_release_requirements_have_acceptance(self):
        for r in self.rows:
            self.assertIn(r[2], ("P0", "P1", "P2", "P3"), r[0])
            if r[2] in ("P0", "P1"):
                self.assertEqual(len(r), 6, r[0])
                self.assertTrue(r[5], r[0])

    def test_tables_exist(self):
        for r in self.rows:
            if len(r) == 6:
                for name in re.findall(r"`(\w+)`", r[4]):
                    self.assertIn(name, self.tables, r[0])

    def test_data_flow_lists_every_table(self):
        section = read("06_data_flow.md").split("## 4.")[1].split("## 5.")[0]
        self.assertEqual(set(re.findall(r"`(\w+)`", section)), self.tables)

    def test_references_point_to_real_requirements(self):
        known = {r[0] for r in self.rows}
        known |= set(re.findall(r"^\| (NFR-\w+-\d+)", read("04_non_functional_requirements.md"), re.M))
        for name in ("02_system_requirements.md", "05_use_cases.md"):
            for ref in re.findall(r"\bN?FR-[A-Z]+-\d+", read(name)):
                self.assertIn(ref, known, name)

    def test_generated_docs_are_up_to_date(self):
        for name, text in gen_data_docs.build().items():
            self.assertEqual(read(name), text, f"{name} 過期，請執行 python scripts/gen_data_docs.py")

    def test_ui_doc_uses_known_screens(self):
        for ref in re.findall(r"\b[A-G]\d{1,2}\b", read("11_ui_ux.md")):
            self.assertIn(ref, self.screens)

    def test_local_links_exist(self):
        for path in [REPO / "README.md", *DOCS.glob("*.md"), *REPO.glob("*/README.md")]:
            for link in re.findall(r"\]\(([^)#\s]+)", path.read_text("utf-8")):
                if "://" not in link:
                    self.assertTrue((path.parent / link).exists(), f"{path.name} → {link}")


if __name__ == "__main__":
    unittest.main()
