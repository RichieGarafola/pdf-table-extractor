"""
PDF Table Extractor + Validator
Streamlit app: upload a PDF, extract its tables, validate quality, clean, and export.
"""

import sys
import io
from pathlib import Path

# Add project root to path so `src` is importable when Streamlit runs from app/
sys.path.insert(0, str(Path(__file__).parent.parent))

import pandas as pd
import streamlit as st

from src.extractor  import extract_tables_from_bytes, extract_tables_from_path, get_pdf_info
from src.validator  import validate_table, summarize_issues
from src.cleaner    import clean_dataframe
from src.exporter   import export_to_csv, export_to_excel, build_export_label

SAMPLE_PDF = Path(__file__).parent.parent / "data" / "sample_report.pdf"

st.set_page_config(
    page_title="PDF Table Extractor",
    page_icon="📄",
    layout="wide",
)

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.title("PDF Table Extractor")
    st.markdown("---")

    use_sample = st.toggle("Use sample PDF", value=True)
    uploaded   = None if use_sample else st.file_uploader(
        "Upload a PDF", type=["pdf"], help="Tables with visible grid lines extract best."
    )

    st.markdown("---")
    st.subheader("Options")
    auto_clean = st.checkbox("Auto-clean tables", value=True,
                             help="Normalize headers, strip whitespace, coerce numerics.")

    st.markdown("---")
    st.info(
        "**Tip:** This extractor works best with PDFs that have explicit table borders "
        "(grid lines). Borderless or image-based tables may not extract correctly."
    )


# ── Load PDF ───────────────────────────────────────────────────────────────────
@st.cache_data(show_spinner="Extracting tables...")
def load_tables_from_bytes(pdf_bytes: bytes) -> list[dict]:
    return extract_tables_from_bytes(pdf_bytes)


@st.cache_data(show_spinner="Extracting tables...")
def load_tables_from_path(path: str) -> list[dict]:
    return extract_tables_from_path(path)


def get_pdf_bytes() -> bytes | None:
    if use_sample:
        if not SAMPLE_PDF.exists():
            st.error("Sample PDF not found. Run `python scripts/create_sample_pdf.py` first.")
            return None
        return SAMPLE_PDF.read_bytes()
    if uploaded is not None:
        return uploaded.read()
    return None


pdf_bytes = get_pdf_bytes()

if pdf_bytes is None:
    st.info("Upload a PDF or enable the sample PDF to get started.")
    st.stop()

# ── Extract ────────────────────────────────────────────────────────────────────
tables = load_tables_from_bytes(pdf_bytes)

if not tables:
    st.warning(
        "No tables were detected in this PDF. "
        "Make sure the PDF contains tables with visible grid lines."
    )
    st.stop()

# ── Header metrics ─────────────────────────────────────────────────────────────
st.header("PDF Table Extractor + Validator")

pages_seen = len({t["page_number"] for t in tables})
total_rows = sum(t["row_count"] for t in tables)

col1, col2, col3 = st.columns(3)
col1.metric("Tables Found",  len(tables))
col2.metric("Pages with Tables", pages_seen)
col3.metric("Total Data Rows",   total_rows)

st.markdown("---")

# ── Per-table sections ─────────────────────────────────────────────────────────
export_items: list[dict] = []   # collected for bulk Excel export

for i, tbl in enumerate(tables):
    label     = build_export_label(tbl["page_number"], tbl["table_index"])
    df_raw    = tbl["dataframe"]
    df_display = clean_dataframe(df_raw) if auto_clean else df_raw

    # Validation always runs on the cleaned version
    issues  = validate_table(df_display, table_label=label)
    summary = summarize_issues(issues)

    # Badge colour
    badge = "green" if summary["passed"] else ("red" if summary["errors"] else "orange")

    with st.expander(
        f"**{label}**  —  {tbl['row_count']} rows × {tbl['col_count']} cols  "
        f"| Page {tbl['page_number']}",
        expanded=(i == 0),
    ):
        # Quality summary row
        qcol1, qcol2, qcol3 = st.columns(3)
        qcol1.metric("Errors",   summary["errors"])
        qcol2.metric("Warnings", summary["warnings"])
        status_text = "PASSED" if summary["passed"] else (
            "ERRORS FOUND" if summary["errors"] else "WARNINGS"
        )
        qcol3.metric("Quality Status", status_text)

        # Issue list
        if issues:
            st.markdown("**Validation Issues**")
            for issue in issues:
                sev = issue["severity"]
                if sev == "ERROR":
                    st.error(f"**{sev}** — {issue['message']}")
                elif sev == "WARNING":
                    st.warning(f"**{sev}** — {issue['message']}")
                else:
                    st.info(f"**{sev}** — {issue['message']}")
        else:
            st.success("All validation checks passed.")

        st.markdown("**Extracted Data**")
        st.dataframe(df_display, use_container_width=True)

        # Per-table CSV download
        csv_buf = export_to_csv(df_display)
        st.download_button(
            label=f"Download {label}.csv",
            data=csv_buf,
            file_name=f"{label}.csv",
            mime="text/csv",
            key=f"csv_{i}",
        )

        export_items.append({"dataframe": df_display, "label": label})

# ── Bulk Excel export ──────────────────────────────────────────────────────────
st.markdown("---")
st.subheader("Bulk Export")
st.caption("Download all extracted tables as a single multi-sheet Excel workbook.")

if export_items:
    xlsx_buf = export_to_excel(export_items)
    st.download_button(
        label="Download All Tables (.xlsx)",
        data=xlsx_buf,
        file_name="extracted_tables.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        key="xlsx_all",
    )

# ── Raw extraction details ─────────────────────────────────────────────────────
with st.expander("Raw Extraction Details", expanded=False):
    for tbl in tables:
        st.markdown(f"**Page {tbl['page_number']}, Table {tbl['table_index'] + 1}** "
                    f"— {tbl['row_count']} rows, {tbl['col_count']} cols")
        with st.expander("Raw rows (as extracted by pdfplumber)", expanded=False):
            for row in tbl["raw_rows"]:
                st.text(row)
