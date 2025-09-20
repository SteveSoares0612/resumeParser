"""Utilities for extracting structured data from resumes."""

from __future__ import annotations

from dataclasses import dataclass, field
import re
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence

try:
    import pdfplumber  # type: ignore
except Exception:  # pragma: no cover - optional dependency at runtime
    pdfplumber = None

try:
    from docx import Document  # type: ignore
except Exception:  # pragma: no cover - optional dependency at runtime
    Document = None


SECTION_ALIASES: Dict[str, Sequence[str]] = {
    "summary": ("professional summary", "profile", "summary"),
    "experience": (
        "experience",
        "professional experience",
        "work experience",
        "employment history",
    ),
    "skills": ("skills", "technical skills", "core competencies"),
    "education": ("education", "educational background", "academic"),
    "certifications": ("certifications", "licenses", "training"),
}

PHONE_RE = re.compile(
    r"(?:(?:\+?\d{1,3}[\s.-]?)?(?:\(\d{2,3}\)[\s.-]?)?\d{3}[\s.-]?\d{4,5}(?:[\s.-]?\d{3,4})?)"
)
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
LINKEDIN_RE = re.compile(r"linkedin\.com/[A-Za-z0-9_\-/]+", re.IGNORECASE)


@dataclass
class ResumeData:
    """Structured representation of a resume."""

    name: str = ""
    contact: Dict[str, str] = field(default_factory=dict)
    summary: str = ""
    skills: List[str] = field(default_factory=list)
    experience: List[str] = field(default_factory=list)
    education: List[str] = field(default_factory=list)
    certifications: List[str] = field(default_factory=list)
    raw_text: str = ""


def load_resume_text(path: Path) -> str:
    """Load resume text from txt, md, pdf or docx files."""

    suffix = path.suffix.lower()
    if suffix in {".txt", ".md"}:
        return path.read_text(encoding="utf-8", errors="ignore")
    if suffix == ".pdf":
        if pdfplumber is None:
            raise RuntimeError("pdfplumber is required to read PDF resumes")
        with pdfplumber.open(str(path)) as pdf:
            return "\n".join(page.extract_text() or "" for page in pdf.pages)
    if suffix == ".docx":
        if Document is None:
            raise RuntimeError("python-docx is required to read DOCX resumes")
        doc = Document(str(path))
        return "\n".join(p.text for p in doc.paragraphs)
    raise ValueError(f"Unsupported resume format: {path.suffix}")


def normalise_line(line: str) -> str:
    return re.sub(r"\s+", " ", line.strip())


def iter_lines(text: str) -> Iterable[str]:
    for raw_line in text.splitlines():
        line = normalise_line(raw_line)
        if line:
            yield line


def detect_name(lines: Sequence[str]) -> str:
    for line in lines[:5]:
        if EMAIL_RE.search(line.lower()):
            continue
        if any(heading in line.lower() for aliases in SECTION_ALIASES.values() for heading in aliases):
            continue
        words = line.split()
        if 1 <= len(words) <= 6:
            return line
    return lines[0] if lines else ""


def extract_contact(text: str) -> Dict[str, str]:
    contact: Dict[str, str] = {}
    email_match = EMAIL_RE.search(text)
    if email_match:
        contact["email"] = email_match.group(0)
    phone_match = PHONE_RE.search(text)
    if phone_match:
        contact["phone"] = phone_match.group(0)
    linkedin_match = LINKEDIN_RE.search(text)
    if linkedin_match:
        contact["linkedin"] = linkedin_match.group(0)
    return contact


def find_section_indices(lines: Sequence[str]) -> Dict[str, int]:
    indices: Dict[str, int] = {}
    lowered = [line.lower() for line in lines]
    for canonical, aliases in SECTION_ALIASES.items():
        for alias in aliases:
            try:
                idx = lowered.index(alias)
            except ValueError:
                continue
            indices[canonical] = idx
            break
    return indices


def slice_section(lines: Sequence[str], start: int, end: Optional[int]) -> List[str]:
    section_lines = [line for line in lines[start:end] if line]
    bulletised: List[str] = []
    current = []
    for line in section_lines:
        if re.match(r"^[•\-*\u2022]", line):
            if current:
                bulletised.append(" ".join(current).strip())
                current = []
            bulletised.append(normalise_line(line.lstrip("•-* ")))
        else:
            if current and (line[0].isupper() and line.endswith(".")):
                current[-1] += " " + line
            else:
                current.append(line)
    if current:
        bulletised.append(" ".join(current).strip())
    return bulletised


class ResumeExtractor:
    """Parse resumes into a normalised :class:`ResumeData`."""

    def __init__(self, *, oil_and_gas_keywords: Optional[Sequence[str]] = None) -> None:
        self.oil_and_gas_keywords = tuple(
            keyword.lower() for keyword in (oil_and_gas_keywords or ())
        )

    def parse_text(self, text: str) -> ResumeData:
        lines = list(iter_lines(text))
        name = detect_name(lines)
        contact = extract_contact(text)
        section_indices = find_section_indices(lines)

        summary = ""
        if "summary" in section_indices:
            start = section_indices["summary"] + 1
            end = min((idx for key, idx in section_indices.items() if idx > start), default=len(lines))
            summary = " ".join(slice_section(lines, start, end))
        else:
            summary = " ".join(lines[1:4]) if len(lines) > 1 else ""

        def extract_list(section: str) -> List[str]:
            if section not in section_indices:
                return []
            start = section_indices[section] + 1
            following = [idx for key, idx in section_indices.items() if idx > section_indices[section]]
            end = min(following) if following else len(lines)
            return slice_section(lines, start, end)

        data = ResumeData(
            name=name,
            contact=contact,
            summary=summary.strip(),
            skills=extract_list("skills"),
            experience=extract_list("experience"),
            education=extract_list("education"),
            certifications=extract_list("certifications"),
            raw_text=text,
        )

        if self.oil_and_gas_keywords:
            data.skills.extend(self._detect_keywords(text))
            data.skills = sorted(set(data.skills), key=str.lower)
        return data

    def _detect_keywords(self, text: str) -> List[str]:
        found = []
        lowered = text.lower()
        for keyword in self.oil_and_gas_keywords:
            if keyword in lowered:
                found.append(keyword.title())
        return found

    def parse_file(self, path: Path) -> ResumeData:
        text = load_resume_text(path)
        return self.parse_text(text)


def extract_resume_data(path: Path, *, oil_and_gas_keywords: Optional[Sequence[str]] = None) -> ResumeData:
    """Convenience wrapper for :class:`ResumeExtractor`."""

    extractor = ResumeExtractor(oil_and_gas_keywords=oil_and_gas_keywords)
    return extractor.parse_file(path)
