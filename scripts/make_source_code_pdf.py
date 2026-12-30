"""Generate docs/EduConnect_Source_Code.pdf — the key source files of the
project formatted as a PDF document (for submission / review).

    ./.venv/Scripts/python scripts/make_source_code_pdf.py
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

from fpdf import FPDF
from fpdf.enums import XPos, YPos
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "EduConnect_Source_Code.pdf"
FONT_REGULAR = "C:/Windows/Fonts/consola.ttf"
FONT_BOLD = "C:/Windows/Fonts/consolab.ttf"

SECTIONS: list[tuple[str, list[str]]] = [
    (
        "Backend - entry point & configuration",
        [
            "backend/app/main.py",
            "backend/app/config.py",
            "backend/app/database.py",
            "backend/app/schemas.py",
        ],
    ),
    (
        "Backend - API routers (auth, analysis, reviews)",
        [
            "backend/app/routers/auth.py",
            "backend/app/routers/analysis.py",
            "backend/app/routers/reviews.py",
        ],
    ),
    (
        "Backend - ML core (lexicon, model inference)",
        [
            "backend/app/ml/lexicon.py",
            "backend/app/ml/predictor.py",
            "backend/app/ml/bilstm.py",
        ],
    ),
    (
        "Backend - analytics service",
        [
            "backend/app/services/analytics.py",
        ],
    ),
    (
        "Frontend - React + Vite",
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


class SourcePDF(FPDF):
    def footer(self) -> None:  # noqa: N802 (fpdf API)
        self.set_y(-10)
        self.set_font("consolas", "", 8)
        self.set_text_color(120, 120, 120)
        self.cell(0, 5, f"EduConnect - Source Code  |  page {self.page_no()}/{{nb}}", align="C")


def main() -> None:
    cmap = TTFont(FONT_REGULAR).getBestCmap()

    def clean(text: str) -> str:
        return "".join(ch if ch == "\n" or ord(ch) in cmap else "?" for ch in text)

    pdf = SourcePDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_font("consolas", "", FONT_REGULAR)
    pdf.add_font("consolas", "B", FONT_BOLD)
    pdf.alias_nb_pages()

    margin = 10
    pdf.set_left_margin(margin)
    pdf.set_right_margin(margin)
    pdf.set_title("EduConnect - Important Source Code")
    pdf.set_author("EduConnect ABSA project")

    # --- Cover / contents -------------------------------------------------
    pdf.add_page()
    pdf.set_font("consolas", "B", 20)
    pdf.ln(20)
    pdf.multi_cell(0, 10, "EduConnect - Important Source Code", align="C",
                  new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font("consolas", "", 11)
    pdf.multi_cell(
        0,
        6,
        clean(
            "Aspect-Based Sentiment Analysis (ABSA) for educational reviews\n"
            f"Generated {date.today().isoformat()}  |  project: {ROOT.name}"
        ),
        align="C",
        new_x=XPos.LMARGIN,
        new_y=YPos.NEXT,
    )
    pdf.ln(6)
    pdf.set_font("consolas", "", 10)
    pdf.multi_cell(
        0,
        5,
        "This document collects the core source files of the project: the FastAPI "
        "backend (API routes, ML inference, analytics), the React frontend, the model "
        "training scripts, the test suite and the database schema. Code is printed "
        "exactly as it exists in the repository.",
        new_x=XPos.LMARGIN,
        new_y=YPos.NEXT,
    )
    pdf.ln(6)
    pdf.set_font("consolas", "B", 13)
    pdf.multi_cell(0, 7, "Contents", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font("consolas", "", 10)
    for i, (title, paths) in enumerate(SECTIONS, start=1):
        pdf.set_text_color(20, 60, 120)
        pdf.set_font("consolas", "B", 10)
        pdf.multi_cell(0, 5.5, f"{i}. {clean(title)}", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.set_text_color(60, 60, 60)
        pdf.set_font("consolas", "", 9)
        for path in paths:
            pdf.set_x(margin + 8)
            pdf.multi_cell(0, 5, f"- {path}", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.ln(2)
    pdf.set_text_color(0, 0, 0)

    # --- Code -------------------------------------------------------------
    line_h = 4.0
    code_size = 7.5
    included = 0
    skipped: list[str] = []

    def ensure_space(needed: float) -> None:
        if pdf.get_y() + needed > pdf.h - 15:
            pdf.add_page()

    for title, paths in SECTIONS:
        pdf.add_page()
        pdf.set_font("consolas", "B", 14)
        pdf.set_text_color(20, 60, 120)
        pdf.multi_cell(0, 7, clean(title), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.set_draw_color(20, 60, 120)
        pdf.set_line_width(0.4)
        y = pdf.get_y() + 1
        pdf.line(margin, y, pdf.w - margin, y)
        pdf.ln(4)

        for rel in paths:
            path = ROOT / rel
            if not path.exists():
                skipped.append(rel)
                continue
            ensure_space(14)
            pdf.set_font("consolas", "B", 10)
            pdf.set_text_color(0, 0, 0)
            pdf.multi_cell(0, 5.5, rel, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
            pdf.ln(1)
            pdf.set_font("consolas", "", code_size)
            pdf.set_text_color(31, 36, 48)

            for line in path.read_text(encoding="utf-8").splitlines():
                ensure_space(line_h)
                pdf.multi_cell(pdf.epw, line_h, clean(line) if line.strip() else " ", align="L",
                               new_x=XPos.LMARGIN, new_y=YPos.NEXT)
            pdf.ln(4)
            included += 1

    OUT.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(OUT))
    print(f"saved -> {OUT}")
    print(f"pages: {pdf.page_no()}  files included: {included}")
    if skipped:
        print("missing (skipped):", ", ".join(skipped))


if __name__ == "__main__":
    main()
