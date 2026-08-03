"""
Generate a realistic sample PDF report with multiple tables for demo/testing.
Run once: python scripts/create_sample_pdf.py
"""

from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak,
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT

OUTPUT = Path(__file__).parent.parent / "data" / "sample_report.pdf"

NAVY  = colors.HexColor("#1B2A4A")
BLUE  = colors.HexColor("#2E5FA3")
LIGHT = colors.HexColor("#D6E4F7")
WHITE = colors.white
GRAY  = colors.HexColor("#F5F5F5")
RED   = colors.HexColor("#E74C3C")
GREEN = colors.HexColor("#2ECC71")


def build_table_style(header_color=BLUE, alt_color=LIGHT):
    return TableStyle([
        ("BACKGROUND",   (0, 0), (-1, 0),  header_color),
        ("TEXTCOLOR",    (0, 0), (-1, 0),  WHITE),
        ("FONTNAME",     (0, 0), (-1, 0),  "Helvetica-Bold"),
        ("FONTSIZE",     (0, 0), (-1, 0),  9),
        ("ALIGN",        (0, 0), (-1, 0),  "CENTER"),
        ("BOTTOMPADDING",(0, 0), (-1, 0),  8),
        ("TOPPADDING",   (0, 0), (-1, 0),  8),
        ("FONTNAME",     (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE",     (0, 1), (-1, -1), 8),
        ("ALIGN",        (1, 1), (-1, -1), "RIGHT"),
        ("ALIGN",        (0, 1), (0, -1),  "LEFT"),
        ("ROWBACKGROUNDS",(0, 1),(-1, -1), [WHITE, alt_color]),
        ("GRID",         (0, 0), (-1, -1), 0.4, colors.HexColor("#CCCCCC")),
        ("LEFTPADDING",  (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING",   (0, 1), (-1, -1), 5),
        ("BOTTOMPADDING",(0, 1), (-1, -1), 5),
    ])


def make_pdf():
    doc = SimpleDocTemplate(
        str(OUTPUT),
        pagesize=letter,
        rightMargin=0.75 * inch,
        leftMargin=0.75 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "title", parent=styles["Title"],
        fontSize=18, textColor=NAVY, spaceAfter=4,
    )
    h2_style = ParagraphStyle(
        "h2", parent=styles["Heading2"],
        fontSize=12, textColor=NAVY, spaceBefore=14, spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "body", parent=styles["Normal"],
        fontSize=9, textColor=colors.HexColor("#444444"), spaceAfter=6,
    )
    caption_style = ParagraphStyle(
        "caption", parent=styles["Normal"],
        fontSize=8, textColor=colors.HexColor("#888888"),
        spaceAfter=10, alignment=TA_CENTER,
    )

    story = []

    # ── Cover / intro ──────────────────────────────────────────────────────────
    story.append(Paragraph("Quarterly Operations Report", title_style))
    story.append(Paragraph("Q4 2025 | Acme Federal Solutions | Prepared: December 2025", body_style))
    story.append(Spacer(1, 0.2 * inch))
    story.append(Paragraph(
        "This report summarizes contract performance, financial results, and "
        "invoice status for Q4 2025. Data is presented across three tables "
        "covering regional revenue, invoice aging, and contract delivery status.",
        body_style,
    ))
    story.append(Spacer(1, 0.3 * inch))

    # ── Table 1: Regional Revenue ──────────────────────────────────────────────
    story.append(Paragraph("Table 1 — Regional Revenue Summary (Q4 2025)", h2_style))
    story.append(Paragraph(
        "Revenue and profit performance by region for the fourth quarter.", body_style
    ))

    t1_data = [
        ["Region", "Revenue", "Cost", "Profit", "Margin %", "Deals"],
        ["Northeast",  "$1,234,500", "$617,250",  "$617,250",  "50.0%", "42"],
        ["Southeast",  "$987,300",   "$543,015",  "$444,285",  "45.0%", "34"],
        ["Midwest",    "$876,100",   "$508,138",  "$367,962",  "42.0%", "29"],
        ["West",       "$1,456,800", "$728,400",  "$728,400",  "50.0%", "51"],
        ["Southwest",  "$654,200",   "$392,520",  "$261,680",  "40.0%", "22"],
        ["TOTAL",      "$5,208,900", "$2,789,323","$2,419,577","46.5%", "178"],
    ]
    t1 = Table(t1_data, colWidths=[1.3*inch, 1.1*inch, 1.1*inch, 1.1*inch, 0.9*inch, 0.7*inch])
    style1 = build_table_style()
    style1.add("FONTNAME",  (0, -1), (-1, -1), "Helvetica-Bold")
    style1.add("BACKGROUND",(0, -1), (-1, -1), LIGHT)
    t1.setStyle(style1)
    story.append(t1)
    story.append(Paragraph("Table 1: Regional revenue summary for Q4 2025.", caption_style))

    # ── Table 2: Invoice Aging ─────────────────────────────────────────────────
    story.append(Spacer(1, 0.2 * inch))
    story.append(Paragraph("Table 2 — Invoice Aging Report", h2_style))
    story.append(Paragraph(
        "Outstanding invoices by aging bucket as of December 31, 2025. "
        "Invoices marked N/A indicate disputed amounts pending resolution.",
        body_style,
    ))

    t2_data = [
        ["Invoice #", "Client", "Issue Date", "Due Date", "Amount", "Days Outstanding", "Status"],
        ["INV-2025-0891", "DoD Cyber Division",    "2025-10-01", "2025-10-31", "$284,500",  "61",  "Overdue"],
        ["INV-2025-0902", "VA Health Analytics",   "2025-10-15", "2025-11-14", "$142,000",  "47",  "Overdue"],
        ["INV-2025-0918", "DHS IT Modernization",  "2025-11-01", "2025-12-01", "$378,250",  "30",  "Overdue"],
        ["INV-2025-0934", "GSA Cloud Services",    "2025-11-15", "2025-12-15", "$215,000",  "16",  "Current"],
        ["INV-2025-0945", "Treasury FMS",           "2025-12-01", "2025-12-31", "N/A",       "0",   "Disputed"],
        ["INV-2025-0956", "OPM HR Support",         "2025-12-10", "2026-01-09", "$98,750",   "0",   "Current"],
        ["INV-2025-0967", "DOE Budget Analytics",  "2025-12-15", "2026-01-14", "$187,300",  "0",   "Current"],
        ["INV-2025-0978", "USDA Data Platform",    "2025-12-20", "2026-01-19", "$76,500",   "0",   "Current"],
        ["INV-2025-0989", "HHS Interoperability",  "2025-12-28", "2026-01-27", "",          "0",   "Pending"],
    ]
    t2 = Table(t2_data, colWidths=[1.15*inch, 1.3*inch, 0.9*inch, 0.9*inch, 0.85*inch, 0.9*inch, 0.8*inch])
    style2 = build_table_style()
    # Highlight overdue rows
    for row_idx in [1, 2, 3]:
        style2.add("TEXTCOLOR", (6, row_idx), (6, row_idx), RED)
        style2.add("FONTNAME",  (6, row_idx), (6, row_idx), "Helvetica-Bold")
    t2.setStyle(style2)
    story.append(t2)
    story.append(Paragraph(
        "Table 2: Invoice aging as of Dec 31, 2025. N/A and blank values indicate "
        "disputed or pending invoices requiring follow-up.",
        caption_style,
    ))

    # ── Page 2 ─────────────────────────────────────────────────────────────────
    story.append(PageBreak())
    story.append(Paragraph("Table 3 — Contract Delivery Status", h2_style))
    story.append(Paragraph(
        "Deliverable completion status for active contracts as of Q4 2025. "
        "On-Time Rate reflects percentage of deliverables submitted by due date.",
        body_style,
    ))

    t3_data = [
        ["Contract #",          "Agency",  "PM",             "Start",      "End",        "Budget",      "Spent",       "% Complete", "On-Time Rate", "Status"],
        ["W15QKN-25-C-0012",    "DoD",     "Alice Morgan",   "2025-01-01", "2026-06-30", "$4,200,000",  "$2,980,000",  "71%",        "96.2%",        "On Track"],
        ["VA118-25-C-0087",     "VA",      "Bob Chen",       "2025-03-01", "2026-02-28", "$2,100,000",  "$1,750,000",  "83%",        "98.1%",        "On Track"],
        ["OPM-25-D-0034",       "OPM",     "Carol Davis",    "2024-07-01", "2026-06-30", "$1,800,000",  "$900,000",    "50%",        "91.4%",        "At Risk"],
        ["HSHQDC-25-C-0451",    "DHS",     "Dan Miller",     "2025-10-01", "2026-03-31", "$850,000",    "$637,500",    "75%",        "100%",         "On Track"],
        ["TREAS-25-C-0198",     "Treasury","Eve Wilson",     "2025-02-01", "2026-04-30", "$3,400,000",  "$2,720,000",  "80%",        "94.7%",        "On Track"],
        ["HHSM-25-C-0763",      "HHS",     "Frank Brown",    "2024-09-01", "2026-04-30", "$5,100,000",  "$3,442,500",  "68%",        "88.9%",        "At Risk"],
        ["DOE-25-BUD-021",      "DoE",     "Grace Lee",      "2025-04-01", "2026-03-31", "$1,200,000",  "$900,000",    "75%",        "100%",         "On Track"],
    ]
    col_w = [1.3*inch, 0.55*inch, 1.05*inch, 0.75*inch, 0.75*inch,
             0.85*inch, 0.85*inch, 0.65*inch, 0.75*inch, 0.72*inch]
    t3 = Table(t3_data, colWidths=col_w)
    style3 = build_table_style()
    # Color At Risk rows
    for row_idx in [3, 6]:
        style3.add("TEXTCOLOR", (9, row_idx), (9, row_idx), RED)
        style3.add("FONTNAME",  (9, row_idx), (9, row_idx), "Helvetica-Bold")
    t3.setStyle(style3)
    story.append(t3)
    story.append(Paragraph(
        "Table 3: Active contract delivery status as of December 31, 2025.",
        caption_style,
    ))

    story.append(Spacer(1, 0.4 * inch))
    story.append(Paragraph(
        "End of Report — For internal use only. Do not distribute.", caption_style
    ))

    doc.build(story)
    print(f"Sample PDF created: {OUTPUT}")


if __name__ == "__main__":
    make_pdf()
