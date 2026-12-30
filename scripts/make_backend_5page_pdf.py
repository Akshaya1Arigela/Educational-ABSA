"""Generate docs/EduConnect_BestBackendCode.pdf — a compact 5-page PDF of the
most important backend source code (FastAPI + ML inference).

    ./.venv/Scripts/python scripts/make_backend_5page_pdf.py
"""

from __future__ import annotations

from pathlib import Path

from fpdf import FPDF
from fpdf.enums import XPos, YPos
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "EduConnect_BestBackendCode.pdf"
FONT_REGULAR = "C:/Windows/Fonts/consola.ttf"
FONT_BOLD = "C:/Windows/Fonts/consolab.ttf"

FILES = [
    ("backend/app/main.py", "FastAPI application entry point"),
    ("backend/app/routers/analysis.py", "Analytics API endpoints"),
    ("backend/app/routers/reviews.py", "Sentiment prediction endpoints"),
    ("backend/app/ml/predictor.py", "ML core: model resolution + aspect-level inference"),
    ("backend/app/ml/lexicon.py", "Lexicon fallback classifier"),
]


class SourcePDF(FPDF):
    def footer(self) -> None:  # noqa: N802 (fpdf API)
        self.set_y(-8)
        self.set_font("consolas", "", 7)
        self.set_text_color(120, 120, 120)
        self.cell(0, 4, f"EduConnect - Key Backend Source Code  |  page {self.page_no()}/{{nb}}", align="C")


def build(font_size: float, line_h: float, cmap: dict, files: list[tuple[str, str]] = FILES) -> int:
    """Render the PDF with the given sizes; return page count."""
    pdf = SourcePDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=12)
    pdf.add_font("consolas", "", FONT_REGULAR)
    pdf.add_font("consolas", "B", FONT_BOLD)
    pdf.alias_nb_pages()
    margin = 10
    pdf.set_left_margin(margin)
    pdf.set_right_margin(margin)
    pdf.set_title("EduConnect - Key Backend Source Code")
    pdf.set_author("EduConnect ABSA project")

    def clean(text: str) -> str:
        return "".join(ch if ord(ch) in cmap else "?" for ch in text)

    def mc(*args, **kwargs) -> None:
        kwargs.setdefault("new_x", XPos.LMARGIN)
        kwargs.setdefault("new_y", YPos.NEXT)
        pdf.multi_cell(*args, **kwargs)

    def ensure_space(needed: float) -> None:
        if pdf.get_y() + needed > pdf.h - 12:
            pdf.add_page()

    pdf.add_page()
    pdf.set_font("consolas", "B", 13)
    mc(0, 6, "EduConnect - Key Backend Source Code", align="C")
    pdf.set_font("consolas", "", 9)
    pdf.set_text_color(80, 80, 80)
    mc(0, 5, "FastAPI + ML inference - Aspect-Based Sentiment Analysis", align="C")
    pdf.set_text_color(31, 36, 48)
    pdf.ln(2)

    for rel, label in files:
        path = ROOT / rel
        ensure_space(14)
        pdf.set_font("consolas", "B", 9.5)
        pdf.set_text_color(20, 60, 120)
        mc(0, 5.5, f"{rel}  -  {label}")
        pdf.set_text_color(31, 36, 48)
        pdf.set_font("consolas", "", font_size)
        for line in path.read_text(encoding="utf-8").splitlines():
            ensure_space(line_h)
            mc(pdf.epw, line_h, clean(line) if line.strip() else " ", align="L")
        pdf.ln(2)

    pdf.output(str(OUT))
    return pdf.page_no()


def main() -> None:
    cmap = TTFont(FONT_REGULAR).getBestCmap()
    # Prefer keeping every file; tighten typography, then trim the least
    # essential file, until the document fits in 5 pages.
    variants = [
        (FILES, [(7.5, 3.7), (7.0, 3.4), (6.5, 3.15)]),
        ([f for f in FILES if f[0] != "backend/app/routers/reviews.py"], [(7.5, 3.7), (7.0, 3.4), (6.5, 3.15), (6.0, 2.95)]),
        (FILES, [(6.0, 2.95), (5.5, 2.75)]),
    ]
    for files, sizes in variants:
        for font_size, line_h in sizes:
            pages = build(font_size, line_h, cmap, files)
            print(f"{len(files)} files, font {font_size}pt / line {line_h}mm -> {pages} pages")
            if pages <= 5:
                print(f"saved -> {OUT}")
                return
    print(f"saved -> {OUT}")


if __name__ == "__main__":
    main()
