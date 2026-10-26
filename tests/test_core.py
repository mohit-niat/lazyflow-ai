"""
LazyFlow AI - Core Test Suite
Tests file organization, safety guardrails, smart renaming, and API endpoints.
"""
import os
import shutil
import tempfile
import unittest
from pathlib import Path

from backend.config import get_category_for_extension, FILE_CATEGORIES
from backend.file_organizer import FileOrganizer, format_file_size
from backend.smart_namer import clean_heuristic_name, SmartNamer


class TestFileOrganizerSafety(unittest.TestCase):
    def setUp(self):
        # Create a temporary directory for safe isolated testing
        self.test_dir = tempfile.mkdtemp(prefix="lazyflow_test_")
        self.test_path = Path(self.test_dir)
        self.organizer = FileOrganizer()

        # Populate sample messy files
        (self.test_path / "notes.txt").write_text("Meeting notes text", encoding="utf-8")
        (self.test_path / "budget.xlsx").write_text("Dummy spreadsheet", encoding="utf-8")
        (self.test_path / "photo.png").write_text("Dummy image", encoding="utf-8")
        (self.test_path / "script.py").write_text("print('hello')", encoding="utf-8")
        (self.test_path / "archive.zip").write_text("Dummy zip", encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_extension_categorization(self):
        self.assertEqual(get_category_for_extension(".txt"), "Documents")
        self.assertEqual(get_category_for_extension(".pdf"), "Documents")
        self.assertEqual(get_category_for_extension(".xlsx"), "Spreadsheets & Data")
        self.assertEqual(get_category_for_extension(".png"), "Images")
        self.assertEqual(get_category_for_extension(".py"), "Code & Development")
        self.assertEqual(get_category_for_extension(".xyz123"), "Other Files")

    def test_format_file_size(self):
        self.assertEqual(format_file_size(500), "500 B")
        self.assertEqual(format_file_size(2048), "2.0 KB")
        self.assertEqual(format_file_size(1024 * 1024 * 5), "5.0 MB")

    def test_scan_folder(self):
        res = self.organizer.scan_folder(self.test_dir)
        self.assertTrue(res["success"])
        self.assertEqual(res["total_files"], 5)
        self.assertIn("Documents", res["categories"])
        self.assertIn("Images", res["categories"])
        self.assertIn("Code & Development", res["categories"])

    def test_preview_does_not_alter_files(self):
        """Preview must NOT modify or move any files on disk."""
        preview_res = self.organizer.generate_preview(self.test_dir)
        self.assertTrue(preview_res["success"])
        self.assertEqual(preview_res["total_files"], 5)
        self.assertEqual(preview_res["moves_planned"], 5)

        # Confirm all 5 original files still exist at their original paths!
        self.assertTrue((self.test_path / "notes.txt").exists())
        self.assertTrue((self.test_path / "photo.png").exists())
        # Destination directories should NOT be created during preview
        self.assertFalse((self.test_path / "Documents").exists())
        self.assertFalse((self.test_path / "Images").exists())

    def test_apply_organization_with_approval(self):
        """Organization only occurs when explicitly called with approved actions."""
        preview_res = self.organizer.generate_preview(self.test_dir)
        actions = preview_res["preview_actions"]

        apply_res = self.organizer.apply_organization(self.test_dir, actions)
        self.assertTrue(apply_res["success"])
        self.assertEqual(apply_res["moved_count"], 5)

        # Confirm files are now organized in category subfolders
        self.assertTrue((self.test_path / "Documents" / "notes.txt").exists())
        self.assertTrue((self.test_path / "Images" / "photo.png").exists())
        self.assertTrue((self.test_path / "Code & Development" / "script.py").exists())
        self.assertFalse((self.test_path / "notes.txt").exists())

    def test_collision_protection(self):
        """Ensure moving never overwrites an existing file."""
        docs_dir = self.test_path / "Documents"
        docs_dir.mkdir(parents=True, exist_ok=True)
        # Create an existing file with the same name
        (docs_dir / "notes.txt").write_text("Original document that must not be deleted!", encoding="utf-8")

        # Now try moving the source notes.txt into Documents
        action = [{
            "current_path": str(self.test_path / "notes.txt"),
            "proposed_path": str(docs_dir / "notes.txt"),
        }]
        res = self.organizer.apply_organization(self.test_dir, action)
        self.assertTrue(res["success"])

        # The existing file must be preserved intact!
        self.assertEqual((docs_dir / "notes.txt").read_text(encoding="utf-8"), "Original document that must not be deleted!")
        # The moved file was renamed safely with an index
        self.assertTrue((docs_dir / "notes_safe_1.txt").exists())


class TestSmartNamer(unittest.TestCase):
    def test_heuristic_cleaning(self):
        # Messy copy
        name1 = "Copy of My Project Draft (1).docx"
        cleaned1 = clean_heuristic_name(name1, convention="snake_case")
        self.assertEqual(cleaned1, "my_project_draft.docx")

        # Redundant finals
        name2 = "Report_final_FINAL_v2.pdf"
        cleaned2 = clean_heuristic_name(name2, convention="snake_case")
        self.assertIn("report", cleaned2)
        self.assertNotIn("final_final", cleaned2)

        # Kebab case
        name3 = "Project Overview 2026.txt"
        cleaned3 = clean_heuristic_name(name3, convention="kebab_case")
        self.assertEqual(cleaned3, "project-overview-2026.txt")


if __name__ == "__main__":
    unittest.main()
