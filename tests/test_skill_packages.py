from __future__ import annotations
import re, sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import build_skill_packages as builder  # noqa: E402
NATIVE_ROOTS=(ROOT/".agents"/"skills",ROOT/".claude"/"skills")
PACK=ROOT/"skills"/"packs"/"acquisition-engine"
SOURCES={
 "acquisition-engine":"skills/packs/acquisition-engine/acquisition-orchestrator/SKILL.md",
 "acquisition-customer-research":"skills/packs/acquisition-engine/customer-research/SKILL.md",
 "acquisition-workforce-sourcing":"skills/packs/acquisition-engine/workforce-sourcing/SKILL.md",
 "acquisition-professional-research":"skills/packs/acquisition-engine/professional-research/SKILL.md",
 "acquisition-target-qualification":"skills/packs/acquisition-engine/target-qualification/SKILL.md",
 "acquisition-outreach":"skills/packs/acquisition-engine/acquisition-outreach/SKILL.md",
 "acquisition-records":"skills/packs/acquisition-engine/acquisition-records/SKILL.md",
 "acquisition-analytics":"skills/packs/acquisition-engine/acquisition-analytics/SKILL.md",
}
class NativeSkillPackageTests(unittest.TestCase):
 def test_native_skill_directories_exist_and_have_frontmatter(self):
  for root in NATIVE_ROOTS:
   for name in SOURCES:
    path=root/name/"SKILL.md"
    with self.subTest(root=root,skill=name):
     self.assertTrue(path.is_file(),f"Missing {path}")
     content=path.read_text(encoding="utf-8"); self.assertTrue(content.startswith("---\n"))
     fm=content.split("---\n",2)[1]
     self.assertRegex(fm,r"(?m)^name:\s*[^\s]+$"); self.assertRegex(fm,r"(?m)^description:\s*.+$")
     self.assertRegex(fm,r"(?m)^version:\s*.+$")
 def test_generated_skill_content_matches_declared_rewrites(self):
  for root in NATIVE_ROOTS:
   for name,source in SOURCES.items():
    expected=builder.apply_rewrites((ROOT/source).read_text(encoding="utf-8"),name)
    actual=(root/name/"SKILL.md").read_text(encoding="utf-8")
    with self.subTest(root=root,skill=name): self.assertEqual(actual,expected)
 def test_declared_references_exist_and_match_canonical_bytes(self):
  for root in NATIVE_ROOTS:
   for name,dependencies in builder.DEPENDENCIES.items():
    for source,destination in dependencies:
     generated=root/name/destination
     with self.subTest(root=root,skill=name,dependency=source):
      self.assertTrue((ROOT/source).is_file(),f"Missing canonical dependency {source}")
      self.assertTrue(generated.is_file(),f"Missing generated dependency {generated}")
      self.assertEqual(generated.read_bytes(),(ROOT/source).read_bytes())
 def test_all_relative_markdown_links_resolve_inside_native_packages(self):
  pattern=re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
  for root in NATIVE_ROOTS:
   for md in root.rglob("*.md"):
    for target in pattern.findall(md.read_text(encoding="utf-8")):
     target=target.strip().split("#",1)[0]
     if not target or re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:",target) or target.startswith("//"): continue
     resolved=(md.parent/target).resolve()
     with self.subTest(root=root,file=md,target=target):
      self.assertTrue(resolved.is_relative_to(root.resolve())); self.assertTrue(resolved.exists(),f"Broken: {md} -> {target}")
 def test_every_pack_file_is_classified(self):
  skills={(ROOT/p).resolve() for p in SOURCES.values()}
  deps={(ROOT/s).resolve() for entries in builder.DEPENDENCIES.values() for s,_ in entries if s.startswith("skills/packs/acquisition-engine/")}
  excluded={(PACK/p).resolve() for p in builder.PACK_EXCLUSIONS}
  actual={p.resolve() for p in PACK.rglob("*") if p.is_file()}; classified=skills|deps|excluded
  self.assertEqual(actual-classified,set(),f"Unclassified: {[str(p.relative_to(ROOT)) for p in actual-classified]}")
  self.assertEqual(classified-actual,set(),f"Missing manifest files: {[str(p.relative_to(ROOT)) for p in classified-actual]}")
 def test_runtime_commands_are_checkout_only(self):
  for name in ("acquisition-records","acquisition-analytics"):
   content=(PACK/builder.SKILLS[name]/"SKILL.md").read_text(encoding="utf-8")
   self.assertIn("not bundled",content); self.assertIn("repository checkout root",content)
 def test_manus_archive_includes_retained_legacy_customer_skills(self):
  import tempfile, zipfile
  with tempfile.TemporaryDirectory() as directory:
   path=Path(directory)/"acquisition-engine.skill"; builder.build_manus(path)
   with zipfile.ZipFile(path) as archive: names=set(archive.namelist())
   for item in ("skills/packs/lead-generation/lead-discovery/SKILL.md","skills/packs/lead-generation/company-research/SKILL.md","skills/packs/lead-generation/google-maps-prospecting/SKILL.md","schemas/lead.schema.json"):
    self.assertIn(item,names)
if __name__=="__main__": unittest.main()
