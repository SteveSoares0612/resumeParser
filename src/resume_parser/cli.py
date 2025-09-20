"""Command line interface for the resume parser."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import List

from .extractor import ResumeExtractor
from .templating import TemplateRenderer

DEFAULT_KEYWORDS = [
    "oil",
    "gas",
    "offshore",
    "drilling",
    "petroleum",
    "refinery",
    "subsea",
    "production",
]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Render resumes into a company template")
    parser.add_argument("input", type=Path, help="Directory containing resume files")
    parser.add_argument("output", type=Path, help="Directory to write templated resumes")
    parser.add_argument(
        "--template",
        type=Path,
        default=Path("templates/oil_and_gas_template.md"),
        help="Template file to render resumes with",
    )
    parser.add_argument(
        "--keywords",
        type=str,
        default="",
        help="Comma separated oil and gas keywords to boost skill extraction",
    )
    parser.add_argument(
        "--format",
        choices=["md", "json"],
        default="md",
        help="Output format. JSON writes structured data files",
    )
    return parser


def collect_resume_files(path: Path) -> List[Path]:
    if path.is_file():
        return [path]
    if not path.exists():
        raise FileNotFoundError(path)
    files: List[Path] = []
    for suffix in ("*.txt", "*.md", "*.pdf", "*.docx"):
        files.extend(path.glob(suffix))
    return sorted(files)


def main(argv: List[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    keywords = [kw.strip() for kw in args.keywords.split(",") if kw.strip()] or DEFAULT_KEYWORDS

    extractor = ResumeExtractor(oil_and_gas_keywords=keywords)
    renderer = TemplateRenderer(args.template)

    args.output.mkdir(parents=True, exist_ok=True)

    files = collect_resume_files(args.input)
    if not files:
        parser.error("No resume files found in input path")

    for file_path in files:
        data = extractor.parse_file(file_path)
        if args.format == "json":
            output_path = args.output / (file_path.stem + ".json")
            output_path.write_text(json.dumps(data.__dict__, indent=2), encoding="utf-8")
        else:
            output_path = args.output / (file_path.stem + ".md")
            renderer.render_to_file(data, output_path)
        print(f"Processed {file_path} -> {output_path}")

    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
