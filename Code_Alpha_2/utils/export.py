from __future__ import annotations

from pathlib import Path
from typing import Iterable, List, Mapping

from docx import Document
from openpyxl import Workbook
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet


def _rows_to_table_data(records: Iterable[Mapping[str, object]]) -> List[List[str]]:
    records = list(records)
    if not records:
        return [["No records found"]]
    headers = list(records[0].keys())
    data = [headers]
    for record in records:
        data.append([str(record.get(header, "")) for header in headers])
    return data


def export_to_pdf(records: Iterable[Mapping[str, object]], output_path: str, title: str = "Chat History Report") -> str:
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    document = SimpleDocTemplate(str(output), pagesize=A4)
    styles = getSampleStyleSheet()
    elements = [Paragraph(title, styles["Title"]), Spacer(1, 12)]
    table_data = _rows_to_table_data(records)
    table = Table(table_data, repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f4b99")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.whitesmoke, colors.lightgrey]),
            ]
        )
    )
    elements.append(table)
    document.build(elements)
    return str(output)


def export_to_excel(records: Iterable[Mapping[str, object]], output_path: str, title: str = "Chat History") -> str:
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = title[:31]

    table_data = _rows_to_table_data(records)
    for row in table_data:
        sheet.append(row)

    workbook.save(str(output))
    return str(output)


def export_to_word(records: Iterable[Mapping[str, object]], output_path: str, title: str = "Chat History Report") -> str:
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    document = Document()
    document.add_heading(title, level=1)

    table_data = _rows_to_table_data(records)
    table = document.add_table(rows=1, cols=len(table_data[0]))
    table.style = "Table Grid"
    headers = table.rows[0].cells
    for index, header in enumerate(table_data[0]):
        headers[index].text = header

    for row in table_data[1:]:
        cells = table.add_row().cells
        for index, value in enumerate(row):
            cells[index].text = value

    document.save(str(output))
    return str(output)
