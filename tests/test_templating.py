from pathlib import Path

from resume_parser.extractor import ResumeData
from resume_parser.templating import TemplateRenderer


def test_template_render(tmp_path):
    data = ResumeData(
        name="Jane Doe",
        contact={"email": "jane@example.com", "phone": "+1 555 000 0000"},
        summary="Petroleum engineer with offshore experience.",
        skills=["Drilling", "Reservoir Management"],
        experience=["Lead Engineer at Oceanic Energy"],
        education=["B.Sc. Petroleum Engineering"],
        certifications=["IWCF Well Control"],
    )
    renderer = TemplateRenderer(Path("templates/oil_and_gas_template.md"))
    output_file = tmp_path / "resume.md"
    renderer.render_to_file(data, output_file)

    content = output_file.read_text()
    assert "Jane Doe" in content
    assert "Lead Engineer at Oceanic Energy" in content
    assert "IWCF Well Control" in content
