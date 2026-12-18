from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NATIVE_ROOTS = (ROOT / ".agents" / "skills", ROOT / ".claude" / "skills")
EXPECTED = (
    "acquisition-engine",
    "acquisition-customer-research",
    "acquisition-workforce-sourcing",
    "acquisition-professional-research",
    "acquisition-target-qualification",
    "acquisition-acquisition-outreach",
    "acquisition-acquisition-records",
    "acquisition-acquisition-analytics",
)


class NativeSkillPackageTests(unittest.TestCase):
    def test_native_skill_directories_exist(self):
        for native_root in NATIVE_ROOTS:
            for skill_name in EXPECTED:
                with self.subTest(root=native_root, skill=skill_name):
                    skill_file = native_root / skill_name / "SKILL.md"
                    self.assertTrue(skill_file.is_file(), f"Missing {skill_file}")
                    content = skill_file.read_text(encoding="utf-8")
                    self.assertTrue(content.startswith("---\n"), skill_file)
                    frontmatter = content.split("---\n", 2)[1]
                    self.assertRegex(frontmatter, r"(?m)^name:\s*[^\s]+$")
                    self.assertRegex(frontmatter, r"(?m)^description:\s*.+$")
                    self.assertRegex(frontmatter, r"(?m)^version:\s*.+$")

    def test_native_copies_match_canonical_sources(self):
        sources = {
            "acquisition-engine": ROOT / "skills/packs/acquisition-engine/acquisition-orchestrator/SKILL.md",
            "acquisition-customer-research": ROOT / "skills/packs/acquisition-engine/customer-research/SKILL.md",
            "acquisition-workforce-sourcing": ROOT / "skills/packs/acquisition-engine/workforce-sourcing/SKILL.md",
            "acquisition-professional-research": ROOT / "skills/packs/acquisition-engine/professional-research/SKILL.md",
            "acquisition-target-qualification": ROOT / "skills/packs/acquisition-engine/target-qualification/SKILL.md",
            "acquisition-acquisition-outreach": ROOT / "skills/packs/acquisition-engine/acquisition-outreach/SKILL.md",
            "acquisition-acquisition-records": ROOT / "skills/packs/acquisition-engine/acquisition-records/SKILL.md",
            "acquisition-acquisition-analytics": ROOT / "skills/packs/acquisition-engine/acquisition-analytics/SKILL.md",
        }
        for native_root in NATIVE_ROOTS:
            for name, source in sources.items():
                with self.subTest(root=native_root, skill=name):
                    actual = (native_root / name / "SKILL.md").read_text(encoding="utf-8")
                    self.assertEqual(actual, source.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
