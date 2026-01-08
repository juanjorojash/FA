import pandas as pd
from pathlib import Path
from pylatex import Document, Package, Command
from pylatex.utils import NoEscape


def load_data(root: Path):
    output_dir = root / "output"
    data_dir = root / "data"
    contribs = pd.read_csv(output_dir / "contributions_enriched.csv")
    totals = pd.read_csv(output_dir / "shareholder_present_totals.csv")
    shareholders = pd.read_csv(data_dir / "shareholders.csv")
    return contribs, totals, shareholders


def add_section(doc: Document, title: str):
    doc.append(Command("section*", title))


def add_dataframe(doc: Document, df: pd.DataFrame, title: str):
    add_section(doc, title)
    # Use pandas to generate a LaTeX longtable and inject it
    df = df.copy()
    num_cols = df.select_dtypes(include="number").columns
    df[num_cols] = df[num_cols].round(2)
    latex_table = df.to_latex(
        index=False, longtable=True, escape=True, float_format="%.2f"
    )
    doc.append(NoEscape(latex_table))


def full_name(row: pd.Series) -> str:
    raw_parts = [
        row.get("name1", ""),
        row.get("name2", ""),
        row.get("lastname1", ""),
        row.get("lastname2", ""),
    ]
    parts = []
    for val in raw_parts:
        if pd.isna(val):
            continue
        s = str(val).strip()
        if s and s.lower() != "nan":
            parts.append(s)
    return " ".join(parts)


def add_contributions_by_shareholder(doc: Document, contribs_with_names: pd.DataFrame, shareholders: pd.DataFrame):
    add_section(doc, "Individual contributions")
    drop_cols = {
                "shareholderId",
                "invoice",
                "id",
                "description",
                "amountCRC",
                "exchangeRate",
                "presentValueDate",
                "name1",
                "name2",
                "lastname1",
                "lastname2",
                "nid"
            }

    for _, sh in shareholders.iterrows():
        sh_id = sh["id"]
        sh_name = full_name(sh)
        doc.append(Command("subsection*", sh_name))
        doc.append(NoEscape(r"\small"))

        sh_contribs = contribs_with_names[contribs_with_names["shareholderId"] == sh_id]
        if sh_contribs.empty:
            doc.append("No contributions recorded.")
            continue

        table_df = sh_contribs.drop(columns=[c for c in drop_cols if c in sh_contribs.columns], errors="ignore")
        num_cols = table_df.select_dtypes(include="number").columns
        table_df[num_cols] = table_df[num_cols].round(2)
        latex_table = table_df.to_latex(
            index=False, longtable=True, escape=True, float_format="%.2f"
        )
        doc.append(NoEscape(latex_table))
        doc.append(NoEscape(r"\normalsize"))


def build_report():
    root = Path(__file__).resolve().parent.parent
    output_dir = root / "output"
    output_dir.mkdir(exist_ok=True)

    contribs, totals, shareholders = load_data(root)

    # Merge shareholder info into contributions for readability
    contribs_with_names = contribs.merge(
        shareholders.rename(columns={"id": "shareholderId"}),
        on="shareholderId",
        how="left",
    )

    #Geometry
    geometry_options = { 
        "left": "22.5mm",
        "right": "16.1mm",
        "top": "48mm",
        "bottom": "25mm",
        "headheight": "12.5mm",
        "footskip": "12.5mm"
    }

    #Document options
    doc = Document(documentclass="article", \
                   fontenc=None, \
                   inputenc=None, \
                   lmodern=False, \
                   textcomp=False, \
                   page_numbers=True, \
                   indent=False, \
                   document_options=["letterpaper"],
                   geometry_options=geometry_options)
    
    #Packages
    doc.packages.append(Package("longtable"))
    doc.packages.append(Package("booktabs"))
    doc.preamble.append(Command("title", "Shareholder Contributions Report"))
    doc.preamble.append(Command("author", "Automated Report"))
    doc.preamble.append(Command("date", NoEscape(r"\today")))
    doc.append(NoEscape(r"\maketitle"))

    add_contributions_by_shareholder(doc, contribs_with_names, shareholders)
    add_dataframe(doc, totals, "Totals and Percentages")

    tex_stem = (output_dir / "report").as_posix()
    pdf_stem = tex_stem

    # Always write the .tex file
    doc.generate_tex(tex_stem)

    # Try to build PDF if LaTeX is available; ignore failures gracefully
    try:
        doc.generate_pdf(pdf_stem, clean_tex=False)
    except Exception as exc:  # noqa: BLE001
        print(f"PDF build skipped/failed: {exc}")

    tex_path = output_dir / "report.tex"
    pdf_path = output_dir / "report.pdf"

    print(f"LaTeX report written to: {tex_path}")
    if pdf_path.exists():
        print(f"PDF report written to: {pdf_path}")
    else:
        print("PDF report not generated (LaTeX compiler not available).")


if __name__ == "__main__":
    build_report()
