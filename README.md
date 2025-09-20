# Resume Parser

This project normalises oil and gas resumes into a standardised company template.

## Features

- Parse `.txt`, `.md`, `.pdf`, and `.docx` resumes.
- Extract key resume sections (summary, skills, experience, education, certifications).
- Auto-detect contact information (email, phone, LinkedIn).
- Boost skill extraction using configurable oil and gas keywords.
- Render structured data into a reusable Markdown template or export JSON files.
- Command line interface for batch processing large resume folders.

## Installation

```bash
pip install -e .
```

## Usage

Prepare a folder with resumes and run:

```bash
resume-parser path/to/resumes output_folder --template templates/oil_and_gas_template.md
```

This writes Markdown files into `output_folder`, one per resume. Use `--format json` to emit JSON instead of Markdown.

### Custom Keywords

Add domain-specific keywords to enrich the skills section:

```bash
resume-parser resumes output --keywords "downstream, upstream, LNG"
```

### Custom Template

Templates are lightweight text files that use double curly braces (`{{ placeholder }}`).
Available placeholders include:

- `{{ name }}` – candidate name.
- `{{ contact_section }}` – formatted contact details.
- `{{ summary_section }}`, `{{ skills_section }}`, `{{ experience_section }}`, `{{ education_section }}`, `{{ certifications_section }}` – optional sections that collapse to an empty string when there is no data.

Point to your template with `--template path/to/template.md`.

> **Optional dependencies**
>
> Reading PDF or DOCX resumes requires installing `pdfplumber` and `python-docx`. Install them manually if needed: `pip install pdfplumber python-docx`.

## Development

Run tests with:

```bash
pytest
```
