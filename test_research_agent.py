"""Tests for the AI Research Agent.

All tests run OFFLINE — none of them touch the network.
"""

import os
import shutil
import tempfile
import unittest

from research_agent import build_report, extract_key_points, save_report, slugify

SAMPLE_TEXT = (
    "Python is a high-level programming language. "
    "Python is easy to learn and read. "
    "Many developers use Python for web development. "
    "Python is also popular for machine learning and data science. "
    "The language was created by Guido van Rossum. "
    "Python has a large community and many libraries."
)


class TestExtractKeyPoints(unittest.TestCase):
    def test_returns_five_points_by_default(self):
        points = extract_key_points(SAMPLE_TEXT)
        self.assertEqual(len(points), 5)

    def test_returns_requested_number(self):
        points = extract_key_points(SAMPLE_TEXT, n=2)
        self.assertEqual(len(points), 2)

    def test_points_are_sentences_from_the_text(self):
        points = extract_key_points(SAMPLE_TEXT, n=3)
        for point in points:
            self.assertIn(point, SAMPLE_TEXT)

    def test_points_keep_original_order(self):
        points = extract_key_points(SAMPLE_TEXT)
        positions = [SAMPLE_TEXT.index(point) for point in points]
        self.assertEqual(positions, sorted(positions))

    def test_empty_text_gives_empty_list(self):
        self.assertEqual(extract_key_points(""), [])


class TestBuildReport(unittest.TestCase):
    def setUp(self):
        self.summary = {
            "title": "Python (programming language)",
            "summary": SAMPLE_TEXT,
            "url": "https://en.wikipedia.org/wiki/Python_(programming_language)",
        }
        self.points = extract_key_points(SAMPLE_TEXT, n=3)

    def test_report_contains_topic_and_summary(self):
        report = build_report("Python", self.summary, ["Guido van Rossum"], self.points)
        self.assertIn("Python (programming language)", report)
        self.assertIn(SAMPLE_TEXT, report)

    def test_report_contains_key_points_and_related(self):
        report = build_report("Python", self.summary, ["Guido van Rossum"], self.points)
        for point in self.points:
            self.assertIn(point, report)
        self.assertIn("Guido van Rossum", report)


class TestSaveReport(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmpdir)

    def test_save_report_writes_file(self):
        path = save_report("Artificial Intelligence", "# Report", output_dir=self.tmpdir)
        self.assertTrue(os.path.exists(path))
        with open(path, encoding="utf-8") as f:
            self.assertEqual(f.read(), "# Report")

    def test_slug_in_file_name(self):
        path = save_report("Python (programming language)", "# Report", output_dir=self.tmpdir)
        self.assertTrue(path.endswith("python-programming-language.md"))


class TestSlugify(unittest.TestCase):
    def test_slugify_removes_spaces_and_brackets(self):
        self.assertEqual(slugify("Python (programming language)"), "python-programming-language")

    def test_slugify_empty_topic(self):
        self.assertEqual(slugify("!!!"), "report")


if __name__ == "__main__":
    unittest.main()
