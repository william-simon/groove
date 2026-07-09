#!/usr/bin/env python3
"""Generate zipped GROOVE sample grammars and a browser manifest."""

from __future__ import annotations

import json
import re
import sys
import zipfile
from dataclasses import dataclass
from pathlib import Path

DESCRIPTION_FILES = ("DESCRIPTION.md", "README.md", "description.md", "readme.md")
FALLBACK_DESCRIPTION = "Sample graph transformation system collected from junit/samples."


@dataclass(frozen=True)
class Sample:
    id: str
    name: str
    source: Path
    zip_name: str
    markdown: str


def main() -> int:
    if len(sys.argv) != 3:
        print("usage: generate_samples.py <samples-root> <output-root>", file=sys.stderr)
        return 2

    samples_root = Path(sys.argv[1]).resolve()
    output_root = Path(sys.argv[2]).resolve()
    output_root.mkdir(parents=True, exist_ok=True)

    samples = discover_samples(samples_root)
    manifest = []
    for sample in samples:
        zip_sample(sample, output_root / sample.zip_name)
        manifest.append(
            {
                "id": sample.id,
                "name": sample.name,
                "zip": f"groove-app/samples/{sample.zip_name}",
                "description": summarize_markdown(sample.markdown),
                "markdown": sample.markdown,
            }
        )

    (output_root / "manifest.json").write_text(
        json.dumps({"defaultSample": "ferryman", "samples": manifest}, indent=2) + "\n",
        encoding="utf-8",
    )
    return 0


def discover_samples(samples_root: Path) -> list[Sample]:
    samples = []
    for source in sorted(samples_root.rglob("*.gps")):
        if not source.is_dir():
            continue
        rel = source.relative_to(samples_root)
        sample_id = "/".join(rel.with_suffix("").parts)
        zip_name = re.sub(r"[^A-Za-z0-9_.-]+", "__", sample_id) + ".gps.zip"
        samples.append(
            Sample(sample_id, title_from_id(sample_id), source, zip_name, read_markdown(source))
        )
    return samples


def title_from_id(sample_id: str) -> str:
    leaf = sample_id.rsplit("/", 1)[-1]
    words = re.split(r"[-_]+", leaf)
    return " ".join(word.upper() if word.isupper() else word.capitalize() for word in words)


def read_markdown(source: Path) -> str:
    for filename in DESCRIPTION_FILES:
        path = source / filename
        if path.is_file():
            return path.read_text(encoding="utf-8").strip()
    return FALLBACK_DESCRIPTION


def summarize_markdown(markdown: str) -> str:
    for block in re.split(r"\n\s*\n", markdown):
        lines = [
            line.strip().lstrip("#").strip()
            for line in block.splitlines()
            if line.strip() and not line.lstrip().startswith("#")
        ]
        if lines:
            return re.sub(r"\s+", " ", " ".join(lines))
    return FALLBACK_DESCRIPTION


def zip_sample(sample: Sample, zip_path: Path) -> None:
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        root_entry = Path(sample.source.name)
        archive.writestr(f"{root_entry.as_posix()}/", "")
        for path in sorted(sample.source.rglob("*")):
            archive_name = root_entry / path.relative_to(sample.source)
            if path.is_dir():
                archive.writestr(f"{archive_name.as_posix()}/", "")
                continue
            if path.is_file():
                archive.write(path, archive_name)


if __name__ == "__main__":
    raise SystemExit(main())
