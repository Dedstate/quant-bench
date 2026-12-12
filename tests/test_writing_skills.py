"""Integrity checks for unmodified, pinned third-party skill files."""
import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "docs/third-party/writing-skills.json"


class WritingSkillsTests(unittest.TestCase):
    def test_pinned_files(self):
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(len(data["sources"]), 2)
        names = {"paper-writing", "paper-review", "paper-policy", "paper-figures-tables", "humanizer-ru"}
        self.assertEqual(set(data["skills"]), names)
        routes = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        for name in names:
            path = f".agents/skills/{name}/SKILL.md"
            self.assertIn(path, routes)
            text = (ROOT / path).read_text(encoding="utf-8")
            header = text.split("---", 2)[1]
            self.assertIn(f"name: {name}", header.splitlines())
            self.assertIn("description:", header)
        for source in data["sources"]:
            self.assertRegex(source["commit"], r"^[0-9a-f]{40}$")
            for path, digest in source["files"].items():
                with self.subTest(path=path):
                    self.assertEqual(hashlib.sha256((ROOT / path).read_bytes()).hexdigest(), digest)
