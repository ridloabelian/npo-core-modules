"""Static integrity checks for all Odoo NPO core modules."""

from __future__ import annotations

import ast
import csv
from pathlib import Path
import py_compile
import unittest
import xml.etree.ElementTree as ET

REPO_ROOT = Path(__file__).resolve().parent.parent
EXPECTED_ACL_HEADER = [
    "id",
    "name",
    "model_id:id",
    "group_id:id",
    "perm_read",
    "perm_write",
    "perm_create",
    "perm_unlink",
]


class TestNpoCoreModulesIntegrity(unittest.TestCase):
    """Validate manifests, Python syntax, XML views/data, and access control CSVs."""

    def setUp(self) -> None:
        self.module_dirs = sorted(p.parent for p in REPO_ROOT.glob("*/__manifest__.py"))
        self.assertGreaterEqual(len(self.module_dirs), 3)

    def test_python_files_compile(self) -> None:
        py_files = sorted(
            p
            for p in REPO_ROOT.rglob("*.py")
            if ".git" not in p.parts and "__pycache__" not in p.parts
        )
        self.assertTrue(py_files)
        for py_file in py_files:
            with self.subTest(file=str(py_file.relative_to(REPO_ROOT))):
                py_compile.compile(str(py_file), doraise=True)

    def test_manifests_and_referenced_files(self) -> None:
        local_modules = {m.name for m in self.module_dirs}
        for mod_dir in self.module_dirs:
            with self.subTest(module=mod_dir.name):
                manifest = ast.literal_eval((mod_dir / "__manifest__.py").read_text(encoding="utf-8"))
                self.assertIsInstance(manifest, dict)
                self.assertTrue(manifest.get("name"))
                self.assertTrue(manifest.get("version"))
                self.assertTrue(manifest.get("license"))
                self.assertTrue(manifest.get("installable", True))
                for rel_path in manifest.get("data", []) + manifest.get("demo", []) + manifest.get("images", []):
                    self.assertTrue(
                        (mod_dir / rel_path).is_file(),
                        f"Missing referenced asset {rel_path} in {mod_dir.name}",
                    )
                for dep in manifest.get("depends", []):
                    if dep.startswith("npo_"):
                        self.assertIn(dep, local_modules, f"Unknown internal dependency {dep}")

    def test_xml_files_well_formed(self) -> None:
        xml_files = sorted(p for p in REPO_ROOT.rglob("*.xml") if ".git" not in p.parts)
        self.assertTrue(xml_files)
        for xml_file in xml_files:
            with self.subTest(file=str(xml_file.relative_to(REPO_ROOT))):
                ET.parse(xml_file)

    def test_ir_model_access_csv_valid(self) -> None:
        csv_files = sorted(REPO_ROOT.rglob("ir.model.access.csv"))
        self.assertEqual(len(csv_files), len(self.module_dirs))
        for csv_file in csv_files:
            with self.subTest(file=str(csv_file.relative_to(REPO_ROOT))):
                with csv_file.open(encoding="utf-8", newline="") as handle:
                    rows = list(csv.reader(handle))
                self.assertGreater(len(rows), 1)
                self.assertEqual(rows[0], EXPECTED_ACL_HEADER)
                seen_ids: set[str] = set()
                for row in rows[1:]:
                    self.assertEqual(len(row), 8)
                    acl_id, _name, model_id, _group_id, p_r, p_w, p_c, p_u = row
                    self.assertTrue(acl_id)
                    self.assertNotIn(acl_id, seen_ids)
                    seen_ids.add(acl_id)
                    self.assertTrue(model_id.startswith("model_") or "." in model_id)
                    for flag in (p_r, p_w, p_c, p_u):
                        self.assertIn(flag, ("0", "1"))


if __name__ == "__main__":
    unittest.main()
