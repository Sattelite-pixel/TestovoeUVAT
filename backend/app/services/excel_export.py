from io import BytesIO
from typing import Any

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

from app.schemas import TreeNodeOut


def _flatten_tree(
    nodes: list[TreeNodeOut],
    prefix: str = "",
    rows: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    if rows is None:
        rows = []
    for i, node in enumerate(nodes, start=1):
        num = f"{prefix}{i}" if prefix else str(i)
        dept_names = ", ".join(d.name for d in node.departments)
        rows.append(
            {
                "number": num,
                "code": node.code,
                "name": node.name,
                "status": "Действующий" if node.status == "active" else "Недействующий",
                "amount": float(node.amount) if node.amount is not None else 0.0,
                "departments": dept_names,
            }
        )
        _flatten_tree(node.children, f"{num}.", rows)
    return rows


def generate_excel(snapshot: list[TreeNodeOut], title: str = "Распределение СПП") -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = "СПП"

    headers = ["№", "Код", "Наименование", "Статус", "Сумма", "Отделы"]
    header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True)

    for col, header in enumerate(headers, start=1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")

    flat = _flatten_tree(snapshot)
    for row_idx, row in enumerate(flat, start=2):
        ws.cell(row=row_idx, column=1, value=row["number"])
        ws.cell(row=row_idx, column=2, value=row["code"])
        ws.cell(row=row_idx, column=3, value=row["name"])
        ws.cell(row=row_idx, column=4, value=row["status"])
        amount_cell = ws.cell(row=row_idx, column=5, value=row["amount"])
        amount_cell.number_format = "#,##0.00"
        ws.cell(row=row_idx, column=6, value=row["departments"])

    for col in ws.columns:
        max_len = max(len(str(cell.value or "")) for cell in col)
        ws.column_dimensions[col[0].column_letter].width = min(max_len + 2, 50)

    ws.cell(row=len(flat) + 3, column=1, value=title).font = Font(bold=True)

    buffer = BytesIO()
    wb.save(buffer)
    return buffer.getvalue()
