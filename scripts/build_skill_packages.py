#!/usr/bin/env python3
"""Build native Codex/Claude skill packages and a Manus archive from canonical sources."""
from __future__ import annotations
import argparse, shutil, zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
PACK=ROOT/"skills"/"packs"/"acquisition-engine"
NATIVE_ROOTS=(ROOT/".agents"/"skills",ROOT/".claude"/"skills")
SKILLS={
 "acquisition-engine":"acquisition-orchestrator",
 "acquisition-customer-research":"acquisition-customer-research",
 "acquisition-workforce-sourcing":"acquisition-workforce-sourcing",
 "acquisition-professional-research":"acquisition-professional-research",
 "acquisition-target-qualification":"acquisition-target-qualification",
 "acquisition-outreach":"acquisition-outreach",
 "acquisition-records":"acquisition-records",
 "acquisition-analytics":"acquisition-analytics",
}
# (canonical repo-relative source, generated-skill-relative destination)
DEPENDENCIES={
 "acquisition-engine":(
  ("skills/packs/acquisition-engine/EXECUTION-CONTRACT.md","references/EXECUTION-CONTRACT.md"),
  ("skills/packs/acquisition-engine/RESEARCH-AND-DATA-GOVERNANCE.md","references/RESEARCH-AND-DATA-GOVERNANCE.md"),
  ("skills/packs/acquisition-engine/customer-research/INSTAGRAM-PROSPECTING.md","references/customer-research/INSTAGRAM-PROSPECTING.md"),
  ("schemas/prospect.schema.json","references/schemas/prospect.schema.json"),
  ("runtime/README.md","references/runtime/README.md")),
 "acquisition-customer-research":(
  ("skills/packs/acquisition-engine/EXECUTION-CONTRACT.md","references/EXECUTION-CONTRACT.md"),
  ("skills/packs/acquisition-engine/RESEARCH-AND-DATA-GOVERNANCE.md","references/RESEARCH-AND-DATA-GOVERNANCE.md"),
  ("skills/packs/acquisition-engine/customer-research/INSTAGRAM-PROSPECTING.md","references/customer-research/INSTAGRAM-PROSPECTING.md"),
  ("skills/packs/lead-generation/lead-discovery/SKILL.md","references/lead-generation/lead-discovery/SKILL.md"),
  ("skills/packs/lead-generation/company-research/SKILL.md","references/lead-generation/company-research/SKILL.md"),
  ("skills/packs/lead-generation/google-maps-prospecting/SKILL.md","references/lead-generation/google-maps-prospecting/SKILL.md"),
  ("schemas/lead.schema.json","references/lead-generation/lead-discovery/schemas/lead.schema.json"),
  ("schemas/prospect.schema.json","references/schemas/prospect.schema.json")),
 "acquisition-workforce-sourcing":(
  ("skills/packs/acquisition-engine/EXECUTION-CONTRACT.md","references/EXECUTION-CONTRACT.md"),
  ("skills/packs/acquisition-engine/RESEARCH-AND-DATA-GOVERNANCE.md","references/RESEARCH-AND-DATA-GOVERNANCE.md"),
  ("skills/packs/acquisition-engine/customer-research/INSTAGRAM-PROSPECTING.md","references/customer-research/INSTAGRAM-PROSPECTING.md"),
  ("schemas/prospect.schema.json","references/schemas/prospect.schema.json")),
 "acquisition-professional-research":(
  ("skills/packs/acquisition-engine/EXECUTION-CONTRACT.md","references/EXECUTION-CONTRACT.md"),
  ("skills/packs/acquisition-engine/RESEARCH-AND-DATA-GOVERNANCE.md","references/RESEARCH-AND-DATA-GOVERNANCE.md"),
  ("skills/packs/acquisition-engine/customer-research/INSTAGRAM-PROSPECTING.md","references/customer-research/INSTAGRAM-PROSPECTING.md"),
  ("schemas/prospect.schema.json","references/schemas/prospect.schema.json")),
 "acquisition-target-qualification":(
  ("skills/packs/acquisition-engine/EXECUTION-CONTRACT.md","references/EXECUTION-CONTRACT.md"),
  ("skills/packs/acquisition-engine/RESEARCH-AND-DATA-GOVERNANCE.md","references/RESEARCH-AND-DATA-GOVERNANCE.md"),
  ("skills/packs/acquisition-engine/customer-research/INSTAGRAM-PROSPECTING.md","references/customer-research/INSTAGRAM-PROSPECTING.md"),
  ("schemas/prospect.schema.json","references/schemas/prospect.schema.json")),
 "acquisition-outreach":(
  ("skills/packs/acquisition-engine/EXECUTION-CONTRACT.md","references/EXECUTION-CONTRACT.md"),
  ("skills/packs/acquisition-engine/RESEARCH-AND-DATA-GOVERNANCE.md","references/RESEARCH-AND-DATA-GOVERNANCE.md"),
  ("skills/packs/acquisition-engine/customer-research/INSTAGRAM-PROSPECTING.md","references/customer-research/INSTAGRAM-PROSPECTING.md"),
  ("skills/packs/acquisition-engine/OPERATIONAL-READINESS.md","references/OPERATIONAL-READINESS.md"),
  ("schemas/prospect.schema.json","references/schemas/prospect.schema.json")),
 "acquisition-records":(
  ("skills/packs/acquisition-engine/EXECUTION-CONTRACT.md","references/EXECUTION-CONTRACT.md"),
  ("skills/packs/acquisition-engine/RESEARCH-AND-DATA-GOVERNANCE.md","references/RESEARCH-AND-DATA-GOVERNANCE.md"),
  ("skills/packs/acquisition-engine/customer-research/INSTAGRAM-PROSPECTING.md","references/customer-research/INSTAGRAM-PROSPECTING.md"),
  ("schemas/prospect.schema.json","references/schemas/prospect.schema.json"),
  ("schemas/prospect.schema.json","references/prospect.schema.json"),
  ("runtime/README.md","references/runtime/README.md")),
 "acquisition-analytics":(
  ("skills/packs/acquisition-engine/EXECUTION-CONTRACT.md","references/EXECUTION-CONTRACT.md"),
  ("skills/packs/acquisition-engine/RESEARCH-AND-DATA-GOVERNANCE.md","references/RESEARCH-AND-DATA-GOVERNANCE.md"),
  ("skills/packs/acquisition-engine/customer-research/INSTAGRAM-PROSPECTING.md","references/customer-research/INSTAGRAM-PROSPECTING.md"),
  ("schemas/prospect.schema.json","references/schemas/prospect.schema.json"),
  ("runtime/README.md","references/runtime/README.md")),
}
# Exact substitutions only; never infer a path.
REWRITES={
 "acquisition-engine":(
  ("../EXECUTION-CONTRACT.md","references/EXECUTION-CONTRACT.md"),
  ("../RESEARCH-AND-DATA-GOVERNANCE.md","references/RESEARCH-AND-DATA-GOVERNANCE.md"),
  ("../customer-research/SKILL.md","../acquisition-customer-research/SKILL.md"),
  ("../workforce-sourcing/SKILL.md","../acquisition-workforce-sourcing/SKILL.md"),
  ("../professional-research/SKILL.md","../acquisition-professional-research/SKILL.md"),
  ("../target-qualification/SKILL.md","../acquisition-target-qualification/SKILL.md")),
 "acquisition-customer-research":(
  ("../EXECUTION-CONTRACT.md","references/EXECUTION-CONTRACT.md"),
  ("../RESEARCH-AND-DATA-GOVERNANCE.md","references/RESEARCH-AND-DATA-GOVERNANCE.md"),
  ("../../lead-generation/lead-discovery/SKILL.md","references/lead-generation/lead-discovery/SKILL.md"),
  ("../../lead-generation/company-research/SKILL.md","references/lead-generation/company-research/SKILL.md"),
  ("../../lead-generation/google-maps-prospecting/SKILL.md","references/lead-generation/google-maps-prospecting/SKILL.md"),
  ("INSTAGRAM-PROSPECTING.md","references/customer-research/INSTAGRAM-PROSPECTING.md")),
 "acquisition-workforce-sourcing":(
  ("../EXECUTION-CONTRACT.md","references/EXECUTION-CONTRACT.md"),
  ("../RESEARCH-AND-DATA-GOVERNANCE.md","references/RESEARCH-AND-DATA-GOVERNANCE.md")),
 "acquisition-professional-research":(
  ("../EXECUTION-CONTRACT.md","references/EXECUTION-CONTRACT.md"),
  ("../RESEARCH-AND-DATA-GOVERNANCE.md","references/RESEARCH-AND-DATA-GOVERNANCE.md")),
 "acquisition-target-qualification":(
  ("../EXECUTION-CONTRACT.md","references/EXECUTION-CONTRACT.md"),
  ("../RESEARCH-AND-DATA-GOVERNANCE.md","references/RESEARCH-AND-DATA-GOVERNANCE.md")),
 "acquisition-outreach":(
  ("../EXECUTION-CONTRACT.md","references/EXECUTION-CONTRACT.md"),
  ("../OPERATIONAL-READINESS.md","references/OPERATIONAL-READINESS.md"),
  ("../../../../runtime/outreach_policy.py","references/runtime/outreach_policy.py"),
  ("../RESEARCH-AND-DATA-GOVERNANCE.md","references/RESEARCH-AND-DATA-GOVERNANCE.md")),
 "acquisition-records":(
  ("../EXECUTION-CONTRACT.md","references/EXECUTION-CONTRACT.md"),
  ("../RESEARCH-AND-DATA-GOVERNANCE.md","references/RESEARCH-AND-DATA-GOVERNANCE.md"),
  ("../../../../schemas/prospect.schema.json","references/prospect.schema.json")),
 "acquisition-analytics":(
  ("../EXECUTION-CONTRACT.md","references/EXECUTION-CONTRACT.md"),
  ("../RESEARCH-AND-DATA-GOVERNANCE.md","references/RESEARCH-AND-DATA-GOVERNANCE.md")),
}
PACK_EXCLUSIONS={
 "README.md":"Human-facing pack overview; not a specialist dependency.",
 "START-HERE-PROMPT.md":"Copy-ready onboarding prompt; not a specialist dependency.",
}
def apply_rewrites(content:str,folder:str)->str:
 for old,new in REWRITES.get(folder,()): content=content.replace(old,new)
 return content
def copy_skill(source:Path,destination:Path,folder:str)->list[Path]:
 destination.mkdir(parents=True,exist_ok=True)
 target=destination/"SKILL.md"
 target.write_text(apply_rewrites(source.read_text(encoding="utf-8"),folder),encoding="utf-8")
 output=[target]
 for source_rel,destination_rel in DEPENDENCIES.get(folder,()):
  dependency=ROOT/source_rel
  if not dependency.is_file(): raise FileNotFoundError(f"Declared dependency missing: {source_rel}")
  target_path=destination/destination_rel
  target_path.parent.mkdir(parents=True,exist_ok=True)
  shutil.copy2(dependency,target_path); output.append(target_path)
 # Ship the shared enforcement module with every native specialist package.
 controls_target_dir=destination/"references"/"runtime"
 controls_target_dir.mkdir(parents=True,exist_ok=True)
 for runtime_name in ("acquisition_controls.py","acquisition_runtime.py","outreach_policy.py","gmail_outreach.py"):
  runtime_source=ROOT/"runtime"/runtime_name
  runtime_target=controls_target_dir/runtime_name
  shutil.copy2(runtime_source,runtime_target); output.append(runtime_target)
 return output
def build_native()->list[Path]:
 output=[]
 for native_root in NATIVE_ROOTS:
  for folder in SKILLS: shutil.rmtree(native_root/folder,ignore_errors=True)
  for folder,source_name in SKILLS.items():
   output.extend(copy_skill(PACK/source_name/"SKILL.md",native_root/folder,folder))
 return output
def build_native_archive(output:Path)->Path:
 output.parent.mkdir(parents=True,exist_ok=True)
 with zipfile.ZipFile(output,"w",compression=zipfile.ZIP_DEFLATED) as archive:
  for native_root in NATIVE_ROOTS:
   for path in sorted(native_root.rglob("*")):
    if path.is_file(): archive.write(path,path.relative_to(ROOT).as_posix())
 return output
def build_universal(output:Path)->Path:
 output.parent.mkdir(parents=True,exist_ok=True)
 with zipfile.ZipFile(output,"w",compression=zipfile.ZIP_DEFLATED) as archive:
  for base in (PACK,ROOT/"skills"/"packs"/"lead-generation",ROOT/"runtime",ROOT/"schemas",ROOT/"adapters"/"universal",ROOT/"adapters"/"muse"):
   for path in sorted(base.rglob("*")):
    if path.is_file(): archive.write(path,path.relative_to(ROOT).as_posix())
 return output
def build_manus(output:Path)->Path:
 output.parent.mkdir(parents=True,exist_ok=True)
 staging=ROOT/".build"/"manus-skill"; shutil.rmtree(staging,ignore_errors=True); staging.mkdir(parents=True)
 shutil.copy2(PACK/"acquisition-orchestrator"/"SKILL.md",staging/"SKILL.md")
 destination=staging/"skills"/"packs"/"acquisition-engine"; destination.parent.mkdir(parents=True,exist_ok=True)
 shutil.copytree(PACK,destination)
 # The customer-research skill delegates to these retained legacy specialists.
 shutil.copytree(ROOT/"skills"/"packs"/"lead-generation",staging/"skills"/"packs"/"lead-generation")
 shutil.copytree(ROOT/"runtime",staging/"runtime")
 (staging/"schemas").mkdir(); shutil.copy2(ROOT/"schemas"/"prospect.schema.json",staging/"schemas"/"prospect.schema.json")
 shutil.copy2(ROOT/"schemas"/"lead.schema.json",staging/"schemas"/"lead.schema.json")
 with zipfile.ZipFile(output,"w",compression=zipfile.ZIP_DEFLATED) as archive:
  for path in sorted(staging.rglob("*")):
   if path.is_file(): archive.write(path,path.relative_to(staging).as_posix())
 shutil.rmtree(ROOT/".build",ignore_errors=True); return output
def main()->None:
 parser=argparse.ArgumentParser(); parser.add_argument("--native-only",action="store_true")
 parser.add_argument("--manus-output",default="dist/acquisition-engine.skill")
 parser.add_argument("--universal-output",default="dist/acquisition-engine-universal.zip"); args=parser.parse_args()
 generated=build_native(); print(f"Generated {len(generated)} native skill/reference files.")
 if not args.native_only:
  output=build_manus(ROOT/args.manus_output); print(f"Built Manus package: {output.relative_to(ROOT)}")
  universal=build_universal(ROOT/args.universal_output); print(f"Built universal package: {universal.relative_to(ROOT)}")
  native=build_native_archive(ROOT/"dist"/"acquisition-engine-native-skills.zip")
  print(f"Built native skills archive: {native.relative_to(ROOT)}")
if __name__=="__main__": main()
