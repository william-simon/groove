#!/usr/bin/env python3
"""Package tutorial sections for the static CheerpJ host."""

from __future__ import annotations

import json
import re
import sys
import zipfile
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Section:
    id: str
    name: str
    source: Path
    grammar: Path
    zip_name: str
    markdown: str


def main() -> int:
    if len(sys.argv) != 3:
        print("usage: generate_sections.py <sections-root> <output-root>", file=sys.stderr)
        return 2

    sections_root = Path(sys.argv[1]).resolve()
    output_root = Path(sys.argv[2]).resolve()
    output_root.mkdir(parents=True, exist_ok=True)

    sections = discover_sections(sections_root)
    manifest = []
    for section in sections:
        zip_section(section, output_root / section.zip_name)
        manifest.append(
            {
                "id": section.id,
                "name": section.name,
                "zip": f"groove-app/sections/{section.zip_name}",
                "description": summarize_markdown(section.markdown),
                "markdown": section.markdown,
            }
        )

    (output_root / "manifest.json").write_text(
        json.dumps({"defaultSection": sections[0].id, "sections": manifest}, indent=2) + "\n",
        encoding="utf-8",
    )
    return 0


def discover_sections(sections_root: Path) -> list[Section]:
    if not sections_root.is_dir():
        raise SystemExit(f"Missing sections root: {sections_root}")

    sections = []
    for source in sorted(path for path in sections_root.iterdir() if path.is_dir()):
        markdown_path = source / "SECTION.md"
        if not markdown_path.is_file():
            raise SystemExit(f"Missing SECTION.md in {source}")
        grammars = sorted(path for path in source.glob("*.gps") if path.is_dir())
        if len(grammars) != 1:
            raise SystemExit(f"Expected exactly one .gps grammar in {source}, found {len(grammars)}")
        section_id = source.name
        zip_name = re.sub(r"[^A-Za-z0-9_.-]+", "__", section_id) + ".gps.zip"
        sections.append(
            Section(
                section_id,
                title_from_markdown(markdown_path.read_text(encoding="utf-8"), section_id),
                source,
                grammars[0],
                zip_name,
                markdown_path.read_text(encoding="utf-8").strip(),
            )
        )
    if not sections:
        raise SystemExit(f"No tutorial sections found in {sections_root}")
    return sections


def title_from_markdown(markdown: str, section_id: str) -> str:
    for line in markdown.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return title_from_id(section_id)


def title_from_id(section_id: str) -> str:
    return " ".join(word.capitalize() for word in re.split(r"[-_]+", section_id))


def summarize_markdown(markdown: str) -> str:
    for block in re.split(r"\n\s*\n", markdown):
        lines = [
            line.strip().lstrip("#").strip()
            for line in block.splitlines()
            if line.strip() and not line.lstrip().startswith("#")
        ]
        if lines:
            return re.sub(r"\s+", " ", " ".join(lines))
    return "GROOVE tutorial section."


def zip_section(section: Section, zip_path: Path) -> None:
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        root_entry = Path(section.grammar.name)
        archive.writestr(f"{root_entry.as_posix()}/", "")
        archive.write(section.source / "SECTION.md", root_entry / "SECTION.md")
        for path in sorted(section.grammar.rglob("*")):
            archive_name = root_entry / path.relative_to(section.grammar)
            if path.is_dir():
                archive.writestr(f"{archive_name.as_posix()}/", "")
            elif path.is_file():
                archive.write(path, archive_name)


if __name__ == "__main__":
    raise SystemExit(main())
