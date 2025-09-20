from pathlib import Path

from resume_parser.extractor import ResumeExtractor

DATA_DIR = Path(__file__).parent / "data" / "resumes"


def test_extract_text_resume():
    extractor = ResumeExtractor(oil_and_gas_keywords=["reservoir", "lng"])
    resume = extractor.parse_file(DATA_DIR / "jane_doe.txt")

    assert resume.name == "Jane Doe"
    assert resume.contact["email"] == "jane.doe@example.com"
    assert "Reservoir simulation and modelling" in resume.skills
    assert any("Oceanic Energy" in exp for exp in resume.experience)
    assert resume.education == [
        "B.Sc. Petroleum Engineering, University of Texas at Austin, 2010"
    ]
    assert "Lng" in {skill.title() for skill in resume.skills}
