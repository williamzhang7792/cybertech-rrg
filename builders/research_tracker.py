"""Generates Precedent_Filing_Tracker.xlsx with three sheets cataloguing SERFF filings and industry sources used in the project."""

from __future__ import annotations

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

from builders._styles import (
    BODY_FONT,
    LIGHT_GRAY,
    THIN_BORDER,
    auto_width,
    freeze_panes,
    write_header_row,
)

# data

PRIMARY_SOURCES = [
    (1, "Selective Insurance — Cyber Liability & Data Breach",
     "SELC-132037951", "PA", "08/2019", "Cyber Liability", "Approved",
     "Selective_Cyber_SELC-132037951.pdf",
     "Rate methodology, expense load (IEE), hazard groups, schedule rating, premium formula"),
    (2, "PICA RRG — Rating Manual",
     "SERT-5SSLYN344", "OK", "11/2003", "Professional Liability", "Filed",
     "PICA_Rating_Manual_SERT-5SSLYN344.pdf",
     "UW guidelines structure, discount schedules, cancellation rules"),
    (3, "PICA RRG — Actuarial Memorandum",
     "SERT-5SSLYN344", "OK", "11/2003", "Professional Liability", "Filed",
     "PICA_Actuarial_Memo_SERT-5SSLYN344.pdf",
     "Actuarial opinion format and language"),
    (4, "PICA RRG — 5-Year Experience & Expense Exhibit",
     "SERT-5SSLYN344", "OK", "11/2003", "Professional Liability", "Filed",
     "PICA_5Yr_Exhibit_SERT-5SSLYN344.pdf",
     "Pro forma line item structure"),
    (5, "PICA RRG — Initial Rates",
     "SERT-5SSLYN344", "OK", "11/2003", "Professional Liability", "Filed",
     "PICA_Initial_Rates_SERT-5SSLYN344.pdf",
     "Rate table format"),
    (6, "Accelerant National — Cyber Suite Coverage Part",
     "SPRO-G134550909", "CA", "2024", "Cyber Liability", "Not verified",
     "Accelerant_Cyber_Suite_SPRO-G134550909.pdf",
     "Policy form language, coverage definitions, exclusions"),
]

SECONDARY_SERFF = [
    (7, "Vouch / State National — Tech Executive Protection",
     "STNA-132007333", "CA", "09/2019", "Tech E&O/D&O/Cyber", "Approved",
     "Vouch_StateNational_STNA-132007333.pdf",
     "Tech company classification, revenue-based sizing"),
    (8, "FCCI — First Choice Cyber Suite",
     "FCCS-133154366", "PA", "02/2023", "Cyber Liability", "Not verified",
     "FCCI_Cyber_Suite_FCCS-133154366.pdf",
     "Rate table format, eligibility criteria, exclusions"),
    (9, "Philadelphia Indemnity — Cyber Security",
     "PHLX-131804819", "CA", "09/2019", "Cyber Liability", "Not verified",
     "Philadelphia_Cyber_PHLX-131804819.pdf",
     "UW guidelines format, regulator objection patterns"),
    (10, "TDC Specialty — CyberGuard Plus",
     "DCTR-132392072", "CA", "09/2020", "Cyber Liability", "Approved",
     "TDC_CyberGuard_DCTR-132392072.pdf",
     "Actuarial memo format, reinsurance approach"),
    (11, "Harco/IAT — D&O Management Liability (Corgi-provided)",
     "PERR-132462902", "PA", "\u2014", "D&O", "Not verified",
     "Harco_DO_PERR-132462902.pdf",
     "Filing format reference"),
    (12, "Hudson — Real Estate Professional Liability (Corgi-provided)",
     "HINC-132456816", "CA", "\u2014", "Professional Liability", "Not verified",
     "Hudson_PL_HINC-132456816.pdf",
     "Filing format reference"),
    (13, "GHARRP — Scope of Coverage",
     "GHAR-133937924", "GA", "01/2024", "Commercial Property", "Approved",
     "GHARRP_Scope_GHAR-133937924.pdf",
     "Georgia policy structure reference"),
    (14, "GHARRP — Response to Objections",
     "GHAR-133937924", "GA", "02/2024", "Commercial Property", "Approved",
     "GHARRP_Objection_Response_GHAR-133937924.pdf",
     "GA regulatory pushback patterns (arbitration, cancellation, punitive damages)"),
]

INDUSTRY_SOURCES = [
    (15,
     'CAS Forum Winter 2005, Conway \u2014 "Ratemaking for Captives and '
     'Alternative Market Vehicles"',
     "Academic Paper",
     "Secondary_Sources/CAS_Ratemaking_Captives_2005.pdf",
     "Captive/RRG ratemaking methodology, management/fronting fee benchmarks (10-12%)"),
    (16,
     "ICI Mutual Insurance Company \u2014 RRG Disclosure",
     "SEC Filing",
     "https://www.sec.gov/Archives/edgar/data/0001040061/"
     "000119312517268502/d448688d4017g.htm",
     "Mandatory RRG disclosure language verbatim"),
    (17,
     'Self-Insurance Market \u2014 "Preparing a Feasibility Study for a '
     'Risk Retention Group"',
     "Industry Article",
     "https://selfinsurancemarket.com/articles/"
     "preparing-a-feasibility-study-for-a-risk-retention-group",
     "$5M minimum premium threshold for RRG viability"),
    (18,
     'Luzern Risk \u2014 "The Feasibility Study: A Captive Blueprint"',
     "Industry Article",
     "https://www.luzernrisk.com/blog-posts/"
     "the-feasibility-study-a-captive-blueprint",
     "Domicile comparison, $1M minimum capital for RRGs"),
    (19,
     'Captive.com \u2014 "Risk Retention Groups: A Basic Overview"',
     "Industry Article",
     "https://www.captive.com/articles/"
     "risk-retention-groups-a-basic-overview",
     "RRG structure, surplus returned to members, member ownership"),
    (20,
     "IBM Cost of a Data Breach Report (2024)",
     "Industry Report",
     "https://www.ibm.com/reports/data-breach",
     "Global avg breach cost $4.88M, severity benchmarks by industry/size"),
    (21,
     "NetDiligence Cyber Claims Study (2024)",
     "Industry Report",
     "https://netdiligence.com/cyber-claims-study-2024-report/",
     "10,000+ claims analyzed, severity distributions by company size"),
    (22,
     "Coveware Quarterly Ransomware Report (Q4 2023)",
     "Industry Report",
     "https://www.coveware.com/blog/tag/Quarterly+Report",
     "Correlated ransomware attack frequency, 29% payment rate, avg ransom $568K"),
    (23,
     "NAIC Risk Retention and Purchasing Group Handbook",
     "Regulatory Guide",
     "https://content.naic.org/sites/default/files/publication-ris-bb-"
     "risk-retention-handbook.pdf",
     "RRG requirements, feasibility study contents, registration process"),
]

SERFF_HEADERS = [
    "#", "Carrier", "SERFF ID", "State", "Filing Date",
    "Line of Business", "Filing Status", "File Name", "",
]

INDUSTRY_HEADERS = [
    "#", "Source", "Type", "URL or File Location", "Key Insight",
]

LINK_FONT = Font(name="Calibri", size=11, color="0563C1", underline="single")


# helpers

def _write_data_rows(ws, start_row: int, rows: list[tuple],
                     wrap_col: int, total_cols: int,
                     *, hyperlink_col: int | None = None) -> int:
    """Write data rows with alternating shading. Returns next empty row."""
    r = start_row
    for idx, row_data in enumerate(rows):
        for c, val in enumerate(row_data, 1):
            cell = ws.cell(row=r, column=c, value=val)
            cell.font = BODY_FONT
            cell.border = THIN_BORDER
            cell.alignment = Alignment(vertical="top", wrap_text=(c == wrap_col))
            if hyperlink_col and c == hyperlink_col and str(val).startswith("http"):
                cell.hyperlink = val
                cell.font = LINK_FONT
        if idx % 2 == 0:
            for c in range(1, total_cols + 1):
                cell = ws.cell(row=r, column=c)
                if cell.fill == PatternFill():
                    cell.fill = LIGHT_GRAY
        r += 1
    return r


# builder

def build(filepath: str) -> None:
    wb = Workbook()

    _build_primary(wb)
    _build_secondary_serff(wb)
    _build_industry(wb)

    if "Sheet" in wb.sheetnames:
        del wb["Sheet"]

    wb.save(filepath)


def _build_primary(wb: Workbook) -> None:
    ws = wb.create_sheet("Primary Sources (SERFF)")
    headers = SERFF_HEADERS.copy()
    headers[-1] = "What I Adapted"
    write_header_row(ws, 1, headers)
    _write_data_rows(ws, 2, PRIMARY_SOURCES, wrap_col=len(headers),
                     total_cols=len(headers))
    auto_width(ws, max_width=55)
    ws.column_dimensions["H"].width = 45
    ws.column_dimensions["I"].width = 55
    freeze_panes(ws)


def _build_secondary_serff(wb: Workbook) -> None:
    ws = wb.create_sheet("Secondary Sources (SERFF)")
    headers = SERFF_HEADERS.copy()
    headers[-1] = "Key Insight"
    write_header_row(ws, 1, headers)
    _write_data_rows(ws, 2, SECONDARY_SERFF, wrap_col=len(headers),
                     total_cols=len(headers))
    auto_width(ws, max_width=55)
    ws.column_dimensions["H"].width = 45
    ws.column_dimensions["I"].width = 55
    freeze_panes(ws)


def _build_industry(wb: Workbook) -> None:
    ws = wb.create_sheet("Industry & Web Sources")
    write_header_row(ws, 1, INDUSTRY_HEADERS)
    _write_data_rows(ws, 2, INDUSTRY_SOURCES, wrap_col=len(INDUSTRY_HEADERS),
                     total_cols=len(INDUSTRY_HEADERS), hyperlink_col=4)
    auto_width(ws, max_width=65)
    ws.column_dimensions["B"].width = 55
    ws.column_dimensions["D"].width = 60
    ws.column_dimensions["E"].width = 55
    freeze_panes(ws)
