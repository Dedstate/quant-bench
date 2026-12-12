"""Starter integrity checks, not tests of the future experiment."""
from pathlib import Path
import re
import unittest
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {'quantization-setup', 'perplexity-evaluation', 'gpu-memory-benchmark', 'research-evidence'}


class HarnessTests(unittest.TestCase):
    def test_required_context(self):
        for name in ('AGENTS.md', 'GOALS.md', 'STATUS.md', 'README.md', 'docs/sources.md', 'docs/environment.md', 'docs/verification.md', 'requirements-experiment.in'):
            with self.subTest(name=name):
                self.assertTrue((ROOT / name).is_file())
                self.assertTrue((ROOT / name).read_text(encoding='utf-8').strip())

    def test_skill_layout_and_metadata(self):
        skills = list((ROOT / '.agents/skills').glob('*/SKILL.md'))
        self.assertTrue(EXPECTED.issubset({p.parent.name for p in skills}))
        for path in skills:
            if path.parent.name not in EXPECTED:
                continue  # Third-party files checked against upstream hashes.
            with self.subTest(path=path):
                text = path.read_text(encoding='utf-8')
                match = re.fullmatch(r'---\nname: ([a-z0-9-]+)\ndescription: ([^\n]+)\n---\n(.+)', text, re.S)
                self.assertIsNotNone(match, 'Expected minimal single-line YAML frontmatter')
                name, description, body = match.groups()
                self.assertEqual(name, path.parent.name)
                self.assertRegex(name, r'^[a-z0-9]+(?:-[a-z0-9]+)*$')
                self.assertLessEqual(len(name), 64)
                self.assertLessEqual(len(description), 1024)
                self.assertTrue(description.strip())
                self.assertTrue(body.strip())

    def test_fallback_routes(self):
        text = (ROOT / 'AGENTS.md').read_text(encoding='utf-8')
        for name in EXPECTED:
            self.assertIn(f'.agents/skills/{name}/SKILL.md', text)
        self.assertIn('GOALS.md', text)
        self.assertIn('STATUS.md', text)

    def test_relative_markdown_links(self):
        docs = [*ROOT.glob('*.md'), *(p for p in ROOT.glob('docs/**/*.md') if 'third-party' not in p.parts), *(ROOT / '.agents/skills' / name / 'SKILL.md' for name in EXPECTED)]
        for path in docs:
            for dest in re.findall(r'\]\(([^)]+)\)', path.read_text(encoding='utf-8')):
                if '://' in dest or dest.startswith('#'):
                    continue
                resolved = (path.parent / unquote(dest.split('#', 1)[0])).resolve()
                with self.subTest(path=path.relative_to(ROOT), destination=dest):
                    self.assertTrue(resolved.is_relative_to(ROOT))
                    self.assertTrue(resolved.exists())


if __name__ == '__main__':
    unittest.main()
