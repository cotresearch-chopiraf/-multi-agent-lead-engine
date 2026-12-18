#!/usr/bin/env python3
"""Build native Codex/Claude skill directories and a Manus-importable .skill archive.

Canonical source: skills/packs/acquisition-engine/
Generated native directories are committed so hosts discover skills immediately.
Run this script after editing canonical source files.
"""
from __future__ import annotations

import argparse
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "skills" / "packs" / "acquisition-engine"
ORCHESTRATOR = PACK / "acquisition-orchestrator" / "SKILL.md"
NATIVE_ROOTS = (ROOT / ".agents" / "skills", ROOT / ".claude" / "skills")
SPECIALISTS = (
    ("acquisition-customer-research", "customer-research"),
    ("acquisition-workforce-sourcing", "workforce-sourcing"),
    ("acquisition-professional-research", "professional-research"),
    ("acquisition-target-qualification", "target-qualification"),
    ("acquisition-outreach", "acquisition-outreach"),
    ("acquisition-records", "acquisition-records"),
    ("acquisition-analytics", "acquisition-analytics"),
)


def copy_skill(source: Path, destination: Path) -> None:
    destination.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination / "SKILL.md")


def build_native() -> list[Path]:
    generated: list[Path] = []
    for native_root in NATIVE_ROOTS:
        for folder in ("acquisition-engine", *(name for name, _ in SPECIALISTS)):
            shutil.rmtree(native_root / folder, ignore_errors=True)
        copy_skill(ORCHESTRATOR, native_root / "acquisition-engine")
        generated.append(native_root / "acquisition-engine" / "SKILL.md")
        for folder, source_name in SPECIALISTS:
            copy_skill(PACK / source_name / "SKILL.md", native_root / folder)
            generated.append(native_root / folder / "SKILL.md")
    return generated


def build_manus(output: Path) -> Path:
    output.parent.mkdir(parents=True, exist_ok=True)
    staging = ROOT / ".build" / "manus-skill"
    shutil.rmtree(staging, ignore_errors=True)
    staging.mkdir(parents=True)
    shutil.copy2(ORCHESTRATOR, staging / "SKILL.md")
    pack_destination = staging / "skills" / "packs" / "acquisition-engine"
    pack_destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(PACK, pack_destination)
    shutil.copytree(ROOT / "runtime", staging / "runtime")
    (staging / "schemas").mkdir()
    shutil.copy2(ROOT / "schemas" / "prospect.schema.json", staging / "schemas" / "prospect.schema.json")
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(staging.rglob("*")):
            if path.is_file():
                archive.write(path, path.relative_to(staging).as_posix())
    shutil.rmtree(ROOT / ".build", ignore_errors=True)
    return output


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--native-only", action="store_true")
    parser.add_argument("--manus-output", default="dist/acquisition-engine.skill")
    args = parser.parse_args()
    generated = build_native()
    print(f"Generated {len(generated)} native SKILL.md files.")
    if not args.native_only:
        output = build_manus(ROOT / args.manus_output)
        print(f"Built Manus package: {output.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
