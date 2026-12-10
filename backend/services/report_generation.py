from pathlib import Path
from datetime import datetime
import json

from xml.sax.saxutils import escape

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)

from docx import Document


PROJECT_ROOT = Path("/work/PolicyLensAI")
REPORT_DIR = PROJECT_ROOT / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)


def load_json_file(path):
    path = Path(path)

    if not path.exists():
        return {}

    try:
        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)
    except Exception as error:
        print(f"File loading warning: {error}")
        return {}


def load_all_project_results():
    return {
        "intelligence": load_json_file(
            PROJECT_ROOT / "data/intelligence_outputs/sample_policy_intelligence.json"
        ),
        "evidence": load_json_file(
            PROJECT_ROOT / "data/evidence_outputs/sample_policy_evidence.json"
        ),
        "comparison": load_json_file(
            PROJECT_ROOT / "data/comparison_outputs/sample_policy_comparison.json"
        ),
        "qa": load_json_file(
            PROJECT_ROOT / "data/qa_outputs/sample_policy_qa.json"
        )
    }


def clean_text(value):
    if value is None:
        return "Not available"

    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False, indent=2)

    return str(value)


def pdf_safe(value):
    return escape(clean_text(value)).replace("\n", "<br/>")


def add_pdf_section(story, heading, content, styles):
    story.append(
        Paragraph(escape(str(heading)), styles["Heading2"])
    )
    story.append(Spacer(1, 8))

    if isinstance(content, dict):
        for key, value in content.items():
            story.append(
                Paragraph(
                    f"<b>{escape(clean_text(key))}</b>",
                    styles["BodyText"]
                )
            )
            story.append(
                Paragraph(pdf_safe(value), styles["BodyText"])
            )
            story.append(Spacer(1, 6))

    elif isinstance(content, list):
        for index, item in enumerate(content, 1):
            story.append(
                Paragraph(
                    f"{index}. {pdf_safe(item)}",
                    styles["BodyText"]
                )
            )
            story.append(Spacer(1, 5))

    else:
        story.append(
            Paragraph(pdf_safe(content), styles["BodyText"])
        )

    story.append(Spacer(1, 14))


def generate_pdf_report(results, output_path=None):
    if output_path is None:
        output_path = REPORT_DIR / "policylens_policy_report.pdf"

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    styles = getSampleStyleSheet()
    story = []

    story.append(
        Paragraph("PolicyLens AI", styles["Title"])
    )

    story.append(
        Paragraph(
            "Policy Intelligence and Legislative Analysis Report",
            styles["Heading2"]
        )
    )

    story.append(
        Paragraph(
            "Generated: " + datetime.now().strftime("%d %B %Y, %H:%M"),
            styles["Normal"]
        )
    )

    story.append(Spacer(1, 20))

    sections = [
        ("Policy Intelligence Analysis", results.get("intelligence", {})),
        ("External Evidence Verification", results.get("evidence", {})),
        ("Comparative Policy Analysis", results.get("comparison", {})),
        ("Interactive Q&A Results", results.get("qa", {}))
    ]

    for heading, content in sections:
        add_pdf_section(story, heading, content, styles)

    document = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        rightMargin=0.65 * inch,
        leftMargin=0.65 * inch,
        topMargin=0.65 * inch,
        bottomMargin=0.65 * inch
    )

    document.build(story)

    return output_path


def add_docx_content(document, value):
    if isinstance(value, dict):
        for key, item in value.items():
            document.add_heading(clean_text(key), level=3)
            add_docx_content(document, item)

    elif isinstance(value, list):
        for item in value:
            document.add_paragraph(
                clean_text(item),
                style="List Bullet"
            )

    else:
        document.add_paragraph(clean_text(value))


def generate_docx_report(results, output_path=None):
    if output_path is None:
        output_path = REPORT_DIR / "policylens_policy_report.docx"

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    document = Document()

    document.add_heading("PolicyLens AI", 0)

    document.add_heading(
        "Policy Intelligence and Legislative Analysis Report",
        level=1
    )

    document.add_paragraph(
        "Generated: " + datetime.now().strftime("%d %B %Y, %H:%M")
    )

    sections = [
        ("Policy Intelligence Analysis", results.get("intelligence", {})),
        ("External Evidence Verification", results.get("evidence", {})),
        ("Comparative Policy Analysis", results.get("comparison", {})),
        ("Interactive Q&A Results", results.get("qa", {}))
    ]

    for heading, content in sections:
        document.add_heading(heading, level=1)
        add_docx_content(document, content)

    document.save(str(output_path))

    return output_path


def generate_all_reports():
    results = load_all_project_results()

    pdf_path = generate_pdf_report(results)
    docx_path = generate_docx_report(results)

    return {
        "pdf": str(pdf_path),
        "docx": str(docx_path)
    }
