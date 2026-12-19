from __future__ import annotations
import re, sys, unittest, zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import build_skill_packages as builder  # noqa: E402
NATIVE_ROOTS=(ROOT/".agents"/"skills",ROOT/".claude"/"skills")
PACK=ROOT/"skills"/"packs"/"acquisition-engine"
CHECKOUT_ONLY_PATHS={"runtime/acquisition_runtime.py","runtime/"}
def source_path(folder:str)->Path:
 return PACK/builder.SKILLS[folder]/"SKILL.md"
class NativeSkillPackageTests(unittest.TestCase):
 def test_every_canonical_skill_declares_contract_and_governance(self):
  required={
   "skills/packs/acquisition-engine/EXECUTION-CONTRACT.md",
   "skills/packs/acquisition-engine/RESEARCH-AND-DATA-GOVERNANCE.md",
  }
  for name in builder.SKILLS:
   declared={source for source,_ in builder.DEPENDENCIES.get(name,())}
   content=source_path(name).read_text(encoding="utf-8")
   with self.subTest(skill=name):
    self.assertTrue(required.issubset(declared),f"{name} missing mandatory package dependencies: {sorted(required-declared)}")
    self.assertIn("EXECUTION-CONTRACT.md",content)
    self.assertIn("RESEARCH-AND-DATA-GOVERNANCE.md",content)
 def test_every_canonical_skill_bundles_contract_schema_reference(self):
  required=("schemas/prospect.schema.json","references/schemas/prospect.schema.json")
  for name in builder.SKILLS:
   declared=set(builder.DEPENDENCIES.get(name,()))
   with self.subTest(skill=name):
    self.assertIn(required,declared,f"{name} must bundle the prospect schema at the path referenced by the execution contract")
 def test_native_skill_directories_exist_and_have_frontmatter(self):
  for root in NATIVE_ROOTS:
   for name in builder.SKILLS:
    path=root/name/"SKILL.md"
    with self.subTest(root=root,skill=name):
     self.assertTrue(path.is_file(),f"Missing {path}")
     content=path.read_text(encoding="utf-8"); self.assertTrue(content.startswith("---\n"))
     fm=content.split("---\n",2)[1]
     self.assertRegex(fm,r"(?m)^name:\s*[^\s]+$"); self.assertRegex(fm,r"(?m)^description:\s*.+$")
     self.assertRegex(fm,r"(?m)^version:\s*.+$")
 def test_generated_skill_content_matches_declared_rewrites(self):
  for root in NATIVE_ROOTS:
   for name in builder.SKILLS:
    expected=builder.apply_rewrites(source_path(name).read_text(encoding="utf-8"),name)
    actual=(root/name/"SKILL.md").read_text(encoding="utf-8")
    with self.subTest(root=root,skill=name): self.assertEqual(actual,expected)
 def test_every_declared_rewrite_is_present_and_applied(self):
  for name,rewrites in builder.REWRITES.items():
   source=source_path(name).read_text(encoding="utf-8")
   generated=builder.apply_rewrites(source,name)
   for old,new in rewrites:
    with self.subTest(skill=name,old=old,new=new):
     self.assertIn(old,source,f"Stale rewrite source; update/remove mapping: {old}")
     self.assertIn(new,generated,f"Rewrite did not produce expected destination: {new}")
     self.assertGreaterEqual(generated.count(new),source.count(new)+source.count(old),f"Rewrite silently failed: {old}")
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
      self.assertTrue(resolved.is_relative_to(root.resolve())); self.assertTrue(resolved.exists(),f"Broken Markdown link: {md} -> {target}")
 def test_backtick_file_paths_resolve_inside_native_packages(self):
  token_pattern=re.compile(r"(?<!`)`([^`\n]+)`(?!`)")
  path_suffixes=(".md",".json",".py",".yaml",".yml",".csv",".toml",".sh",".txt")
  for root in NATIVE_ROOTS:
   for md in root.rglob("*.md"):
    content=md.read_text(encoding="utf-8")
    for token in token_pattern.findall(content):
     target=token.strip().rstrip(".,;:")
     if not target or any(ch.isspace() for ch in target) or "://" in target: continue
     if not ("/" in target or target.endswith(path_suffixes)): continue
     if target in CHECKOUT_ONLY_PATHS: continue
     if target.startswith(("/", "~")): continue
     resolved=(md.parent/target).resolve()
     with self.subTest(root=root,file=md,target=target):
      self.assertTrue(resolved.is_relative_to(root.resolve()),f"Path escapes package: {md} -> {target}")
      self.assertTrue(resolved.exists(),f"Broken backtick path: {md} -> {target}")
 def test_every_pack_file_is_classified(self):
  skills={(PACK/builder.SKILLS[name]/"SKILL.md").resolve() for name in builder.SKILLS}
  deps={(ROOT/source).resolve() for entries in builder.DEPENDENCIES.values() for source,_ in entries if source.startswith("skills/packs/acquisition-engine/")}
  excluded={(PACK/name).resolve() for name in builder.PACK_EXCLUSIONS}
  actual={p.resolve() for p in PACK.rglob("*") if p.is_file()}; classified=skills|deps|excluded
  self.assertEqual(actual-classified,set(),f"Unclassified: {[str(p.relative_to(ROOT)) for p in actual-classified]}")
  self.assertEqual(classified-actual,set(),f"Missing manifest files: {[str(p.relative_to(ROOT)) for p in classified-actual]}")
 def test_runtime_controls_are_bundled_in_every_native_skill(self):
  for root in NATIVE_ROOTS:
   for name in builder.SKILLS:
    runtime_dir=root/name/"references"/"runtime"
    with self.subTest(root=root,skill=name):
     self.assertTrue((runtime_dir/"acquisition_controls.py").is_file())
     self.assertTrue((runtime_dir/"acquisition_runtime.py").is_file())
     self.assertTrue((runtime_dir/"outreach_policy.py").is_file())
     self.assertTrue((runtime_dir/"gmail_outreach.py").is_file())

 def test_universal_package_contains_canonical_and_legacy_payload(self):
  import tempfile
  with tempfile.TemporaryDirectory() as directory:
   path=Path(directory)/"universal.zip"; builder.build_universal(path)
   with zipfile.ZipFile(path) as archive: names=set(archive.namelist())
   self.assertIn("adapters/universal/AGENT-INTEGRATION.md",names)
   self.assertIn("adapters/muse/MUSE-ACQUISITION-PLAYBOOK.md",names)
   self.assertIn("runtime/acquisition_controls.py",names)
   self.assertIn("runtime/acquisition_runtime.py",names)
   self.assertIn("runtime/outreach_policy.py",names)
   self.assertIn("runtime/gmail_outreach.py",names)
   self.assertIn("schemas/prospect.schema.json",names)
   self.assertIn("skills/packs/lead-generation/lead-discovery/SKILL.md",names)
   for name in builder.SKILLS.values():
    self.assertIn("skills/packs/acquisition-engine/"+name+"/SKILL.md",names)

 def test_native_archive_contains_both_native_hosts_and_runtime(self):
  import tempfile
  with tempfile.TemporaryDirectory() as directory:
   path=Path(directory)/"native.zip"; builder.build_native_archive(path)
   with zipfile.ZipFile(path) as archive: names=set(archive.namelist())
   for root in (".agents/skills",".claude/skills"):
    self.assertIn(root+"/acquisition-engine/SKILL.md",names)
    self.assertIn(root+"/acquisition-engine/references/runtime/acquisition_controls.py",names)
    self.assertIn(root+"/acquisition-engine/references/runtime/acquisition_runtime.py",names)
    self.assertIn(root+"/acquisition-engine/references/runtime/outreach_policy.py",names)
    self.assertIn(root+"/acquisition-engine/references/runtime/gmail_outreach.py",names)

 def test_manus_archive_contains_complete_declared_payload(self):
  import tempfile
  with tempfile.TemporaryDirectory() as directory:
   path=Path(directory)/"acquisition-engine.skill"; builder.build_manus(path)
   with zipfile.ZipFile(path) as archive: names=set(archive.namelist())
   expected={"SKILL.md"}
   expected.update("skills/packs/acquisition-engine/"+p.relative_to(PACK).as_posix() for p in PACK.rglob("*") if p.is_file())
   legacy=ROOT/"skills"/"packs"/"lead-generation"
   expected.update("skills/packs/lead-generation/"+p.relative_to(legacy).as_posix() for p in legacy.rglob("*") if p.is_file())
   runtime=ROOT/"runtime"
   expected.update("runtime/"+p.relative_to(runtime).as_posix() for p in runtime.rglob("*") if p.is_file())
   expected.update(("schemas/prospect.schema.json","schemas/lead.schema.json"))
   self.assertEqual(names,expected,f"Manus archive mismatch; missing={sorted(expected-names)}, unexpected={sorted(names-expected)}")
if __name__=="__main__": unittest.main()
