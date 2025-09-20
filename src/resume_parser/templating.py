"""Render resumes into plain-text templates without external dependencies."""

from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
import re

from .extractor import ResumeData

PLACEHOLDER_RE = re.compile(r"{{\s*(?P<name>[a-zA-Z0-9_]+)\s*}}")


class TemplateRenderer:
    """Render :class:`ResumeData` into a textual template."""

    def __init__(self, template_path: Path) -> None:
        self.template_path = template_path
        self.template_text = template_path.read_text(encoding="utf-8")

    def _build_sections(self, data: ResumeData) -> Dict[str, str]:
        context = {k: str(v) for k, v in asdict(data).items() if isinstance(v, (str, int, float))}
        contact_lines = []
        email = data.contact.get("email")
        phone = data.contact.get("phone")
        linkedin = data.contact.get("linkedin")
        if email:
            context["contact_email"] = email
            contact_lines.append(f"- Email: {email}")
        if phone:
            context["contact_phone"] = phone
            contact_lines.append(f"- Phone: {phone}")
        if linkedin:
            context["contact_linkedin"] = linkedin
            contact_lines.append(f"- LinkedIn: {linkedin}")
        context["contact_section"] = "\n".join(["**Contact**", *contact_lines]) if contact_lines else ""

        def render_list(title: str, items: list[str]) -> str:
            if not items:
                return ""
            bullets = "\n".join(f"- {item}" for item in items)
            return f"## {title}\n{bullets}"

        context["summary_section"] = (
            f"## Professional Summary\n{data.summary}" if data.summary else ""
        )
        context["skills_section"] = render_list("Core Skills", data.skills)
        context["experience_section"] = render_list("Experience Highlights", data.experience)
        context["education_section"] = render_list("Education", data.education)
        context["certifications_section"] = render_list(
            "Certifications & Training", data.certifications
        )
        context.setdefault("name", data.name)
        return context

    def render(self, data: ResumeData) -> str:
        context = self._build_sections(data)

        def replace(match: re.Match[str]) -> str:
            key = match.group("name")
            return context.get(key, "")

        return PLACEHOLDER_RE.sub(replace, self.template_text).strip() + "\n"

    def render_to_file(self, data: ResumeData, output_path: Path) -> None:
        output_path.write_text(self.render(data), encoding="utf-8")
