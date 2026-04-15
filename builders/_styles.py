"""Shared openpyxl formatting helpers for all workbook builders."""

from __future__ import annotations

from typing import List, Optional

from openpyxl.styles import (
    Alignment,
    Border,
    Font,
    PatternFill,
    Side,
)
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.worksheet import Worksheet

# colors
LIGHT_BLUE = PatternFill("solid", fgColor="DCE6F1")   # input cells
HEADER_FILL = PatternFill("solid", fgColor="4472C4")   # section headers
SUBHEADER_FILL = PatternFill("solid", fgColor="D6E4F0") # sub-headers
WHITE_FILL = PatternFill("solid", fgColor="FFFFFF")
LIGHT_GRAY = PatternFill("solid", fgColor="F2F2F2")    # alternating rows
SOURCE_FILL = PatternFill("solid", fgColor="FFF2CC")    # citation rows
OPEN_ITEM_FILL = PatternFill("solid", fgColor="FFE0E0") # open-item rows

# fonts
HEADER_FONT = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
SUBHEADER_FONT = Font(name="Calibri", size=11, bold=True)
BODY_FONT = Font(name="Calibri", size=11)
TITLE_FONT = Font(name="Calibri", size=14, bold=True)
SOURCE_FONT = Font(name="Calibri", size=9, italic=True)
METHODOLOGY_FONT = Font(name="Consolas", size=10)

# borders
THIN_BORDER = Border(
    left=Side(style="thin"),
    right=Side(style="thin"),
    top=Side(style="thin"),
    bottom=Side(style="thin"),
)

# number formats
CURRENCY_FMT = '$#,##0'
CURRENCY_DETAIL_FMT = '$#,##0.00'
PCT_FMT = '0.0%'
PCT_DETAIL_FMT = '0.00%'
NUMBER_FMT = '#,##0'
RATIO_FMT = '0.00'


# cell helpers

def write_title(ws: Worksheet, row: int, col: int, text: str) -> None:
    """Write a bold title cell."""
    cell = ws.cell(row=row, column=col, value=text)
    cell.font = TITLE_FONT


def write_header_row(ws: Worksheet, row: int, headers: List[str],
                     start_col: int = 1) -> None:
    """Write a colored header row."""
    for i, h in enumerate(headers):
        cell = ws.cell(row=row, column=start_col + i, value=h)
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(horizontal="center", wrap_text=True)
        cell.border = THIN_BORDER


def write_subheader_row(ws: Worksheet, row: int, headers: List[str],
                        start_col: int = 1) -> None:
    """Write a lightly-colored sub-header row."""
    for i, h in enumerate(headers):
        cell = ws.cell(row=row, column=start_col + i, value=h)
        cell.font = SUBHEADER_FONT
        cell.fill = SUBHEADER_FILL
        cell.alignment = Alignment(horizontal="center", wrap_text=True)
        cell.border = THIN_BORDER


def style_input_cell(ws: Worksheet, row: int, col: int) -> None:
    """Highlight an assumption / input cell with light-blue fill."""
    cell = ws.cell(row=row, column=col)
    cell.fill = LIGHT_BLUE
    cell.border = THIN_BORDER


def style_body_cell(ws: Worksheet, row: int, col: int,
                    fmt: Optional[str] = None) -> None:
    """Apply standard body formatting; optionally set number format."""
    cell = ws.cell(row=row, column=col)
    cell.font = BODY_FONT
    cell.border = THIN_BORDER
    if fmt:
        cell.number_format = fmt


def write_label_value(ws: Worksheet, row: int, label: str, value,
                      fmt: Optional[str] = None, is_input: bool = False,
                      label_col: int = 1, value_col: int = 2) -> None:
    """Write a label in col A and a value in col B (or specified cols)."""
    cell_label = ws.cell(row=row, column=label_col, value=label)
    cell_label.font = BODY_FONT
    cell_label.border = THIN_BORDER

    cell_val = ws.cell(row=row, column=value_col, value=value)
    cell_val.font = BODY_FONT
    cell_val.border = THIN_BORDER
    if fmt:
        cell_val.number_format = fmt
    if is_input:
        cell_val.fill = LIGHT_BLUE


def write_source_cell(ws: Worksheet, row: int, col: int, text: str) -> None:
    """Write a source-citation string into *col* at *row*."""
    cell = ws.cell(row=row, column=col, value=text)
    cell.font = SOURCE_FONT
    cell.border = THIN_BORDER


def add_sources_section(ws: Worksheet, start_row: int,
                        sources: List[str]) -> int:
    """Write a "Sources" block starting at *start_row*. Returns next row."""
    row = start_row + 1
    cell = ws.cell(row=row, column=1, value="SOURCES")
    cell.font = SUBHEADER_FONT
    cell.fill = SOURCE_FILL
    row += 1
    for src in sources:
        cell = ws.cell(row=row, column=1, value=src)
        cell.font = SOURCE_FONT
        cell.fill = SOURCE_FILL
        row += 1
    return row


def add_open_items_section(ws: Worksheet, start_row: int,
                           items: List[str]) -> int:
    """Write an 'OPEN ITEMS' block starting at *start_row*. Returns next row."""
    row = start_row + 1
    cell = ws.cell(row=row, column=1, value="OPEN ITEMS \u2014 LEGAL REVIEW REQUIRED")
    cell.font = SUBHEADER_FONT
    cell.fill = OPEN_ITEM_FILL
    row += 1
    for item in items:
        cell = ws.cell(row=row, column=1, value=item)
        cell.font = SOURCE_FONT
        cell.fill = OPEN_ITEM_FILL
        row += 1
    return row


# worksheet-level helpers

def auto_width(ws: Worksheet, min_width: int = 10, max_width: int = 45) -> None:
    """Auto-fit column widths based on content length."""
    for col_cells in ws.columns:
        max_len = 0
        col_letter = get_column_letter(col_cells[0].column)
        for cell in col_cells:
            if cell.value is not None:
                val_str = str(cell.value)
                max_len = max(max_len, len(val_str))
        adjusted = min(max(max_len + 3, min_width), max_width)
        ws.column_dimensions[col_letter].width = adjusted


def freeze_panes(ws: Worksheet, cell: str = "B2") -> None:
    """Freeze rows above and columns left of *cell*."""
    ws.freeze_panes = cell
