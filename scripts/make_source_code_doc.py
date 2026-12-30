"""Generate docs/EduConnect_Source_Code.docx — the key source files of the
project formatted as a Word document (for submission / review).

    ./.venv/Scripts/python scripts/make_source_code_doc.py
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

from docx import Document
from docx.shared import Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "EduConnect_Source_Code.docx"

SECTIONS: list[tuple[str, list[str]]] = [
    (
        "Backend — entry point & configuration",
        [
            "backend/app/main.py",
            "backend/app/config.py",
            "backend/app/database.py",
            "backend/app/schemas.py",
        ],
    ),
    (
        "Backend — API routers (auth, analysis, reviews)",
        [
            "backend/app/routers/auth.py",
            "backend/app/routers/analysis.py",
            "backend/app/routers/reviews.py",
        ],
    ),
    (
        "Backend — ML core (lexicon, model inference)",
        [
            "backend/app/ml/lexicon.py",
            "backend/app/ml/predictor.py",
            "backend/app/ml/bilstm.py",
        ],
    ),
    (
        "Backend — analytics service",
        [
            "backend/app/services/analytics.py",
        ],
    ),
    (
        "Frontend — React + Vite",
        [
            "frontend/src/App.jsx",
            "frontend/src/api/client.js",
            "frontend/src/context/AuthContext.jsx",
            "frontend/src/pages/Analyze.jsx",
            "frontend/src/pages/Compare.jsx",
            "frontend/src/components/Charts.jsx",
        ],
    ),
    (
        "Model training scripts",
        [
            "notebooks/train_bilstm.py",
            "notebooks/train_bert.py",
            "notebooks/eda.py",
        ],
    ),
    (
        "Tests",
        [
            "tests/test_api.py",
            "tests/test_ml.py",
        ],
    ),
    (
        "Database schema (Supabase / PostgreSQL)",
        [
            "docs/supabase_schema.sql",
        ],
    ),
]


def add_code(doc: Document, text: str) -> None:
    """Append the code as paragraphs in a monospace font, preserving lines."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        run = p.add_run(line if line.strip() else " ")
        run.font.name = "Consolas"
        run.font.size = Pt(8.5)
        run.font.color.rgb = RGBColor(0x1F, 0x24, 0x30)


def main() -> None:
    doc = Document()

    # Narrow margins so wide code lines fit on the page.
    for section in doc.sections:
        section.left_margin = section.right_margin = Pt(40)
        section.top_margin = section.bottom_margin = Pt(50)

    doc.add_heading("EduConnect — Important Source Code", level=0)
    sub = doc.add_paragraph()
    run = sub.add_run(
        "Aspect-Based Sentiment Analysis (ABSA) for educational reviews\n"
        f"Generated {date.today().isoformat()} · project: {ROOT.name}"
    )
    run.italic = True
    run.font.size = Pt(10)

    doc.add_paragraph(
        "This document collects the core source files of the project: the FastAPI "
        "backend (API routes, ML inference, analytics), the React frontend, the model "
        "training scripts, the test suite and the database schema. Code is printed "
        "exactly as it exists in the repository."
    )

    # Contents list
    doc.add_heading("Contents", level=1)
    for title, paths in SECTIONS:
        p = doc.add_paragraph(style="List Number")
        p.add_run(title).bold = True
        for path in paths:
            doc.add_paragraph(path, style="List Bullet")

    included = 0
    skipped: list[str] = []
    for title, paths in SECTIONS:
        doc.add_page_break()
        doc.add_heading(title, level=1)
        for rel in paths:
            path = ROOT / rel
            if not path.exists():
                skipped.append(rel)
                continue
            doc.add_heading(rel, level=2)
            add_code(doc, path.read_text(encoding="utf-8"))
            included += 1

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print(f"saved -> {OUT}")
    print(f"files included: {included}")
    if skipped:
        print("missing (skipped):", ", ".join(skipped))


if __name__ == "__main__":
    main()
