from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NATIVE_ROOTS = (ROOT / ".agents" / "skills", ROOT / ".claude" / "skills")
SOURCES = {
    "acquisition-engine": "skills/packs/acquisition-engine/acquisition-orchestrator/SKILL.md",
    "acquisition-customer-research": "skills/packs/acquisition-engine/customer-research/SKILL.md",
    "acquisition-workforce-sourcing": "skills/packs/acquisition-engine/workforce-sourcing/SKILL.md",
    "acquisition-professional-research": "skills/packs/acquisition-engine/professional-research/SKILL.md",
    "acquisition-target-qualification": "skills/packs/acquisition-engine/target-qualification/SKILL.md",
    "acquisition-outreach": "skills/packs/acquisition-engine/acquisition-outreach/SKILL.md",
    "acquisition-records": "skills/packs/acquisition-engine/acquisition-records/SKILL.md",
    "acquisition-analytics": "skills/packs/acquisition-engine/acquisition-analytics/SKILL.md",
}


class NativeSkillPackageTests(unittest.TestCase):
    def test_native_skill_directories_exist_and_have_frontmatter(self):
        for native_root in NATIVE_ROOTS:
            for skill_name in SOURCES:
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
        for native_root in NATIVE_ROOTS:
            for name, source_path in SOURCES.items():
                with self.subTest(root=native_root, skill=name):
                    actual = (native_root / name / "SKILL.md").read_text(encoding="utf-8")
                    expected = (ROOT / source_path).read_text(encoding="utf-8")
                    self.assertEqual(actual, expected)


    def test_customer_research_governance_and_instagram_modules_exist(self):
        pack = ROOT / "skills" / "packs" / "acquisition-engine"
        governance = pack / "RESEARCH-AND-DATA-GOVERNANCE.md"
        instagram = pack / "customer-research" / "INSTAGRAM-PROSPECTING.md"
        customer_skill = (pack / "customer-research" / "SKILL.md").read_text(encoding="utf-8")
        contract = (pack / "EXECUTION-CONTRACT.md").read_text(encoding="utf-8")
        self.assertTrue(governance.is_file())
        self.assertTrue(instagram.is_file())
        self.assertIn("Instagram", customer_skill)
        self.assertIn("RESEARCH-AND-DATA-GOVERNANCE.md", contract)
        instagram_text = instagram.read_text(encoding="utf-8")
        self.assertIn("Organic posts do not reveal paid-ad performance", instagram_text)
        self.assertIn("automated engagement", instagram_text)


if __name__ == "__main__":
    unittest.main()
