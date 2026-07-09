"""Export filtered domains to Excel."""

from datetime import date
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font

from config import OUTPUT_DIR


def save_to_excel(rows: list[dict], output_path: Path | None = None) -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    if output_path is None:
        output_path = OUTPUT_DIR / f"domains_{date.today().isoformat()}.xlsx"

    wb = Workbook()
    ws = wb.active
    ws.title = "Filtered Domains"

    headers = [
        "Domain",
        "Status",
        "End Date",
        "Days Left",
        "Length",
        "Matched Keywords",
    ]
    ws.append(headers)
    for cell in ws[1]:
        cell.font = Font(bold=True)

    for row in rows:
        end = row.get("end_date")
        end_str = end.strftime("%Y-%m-%d") if end else ""
        days = row.get("days_left", "")
        ws.append(
            [
                row.get("domain", ""),
                row.get("status", ""),
                end_str,
                days if days != "" else "",
                row.get("length", ""),
                row.get("matched_keywords", ""),
            ]
        )

    # Auto-width columns (simple)
    for col in ws.columns:
        max_len = max(len(str(c.value or "")) for c in col)
        ws.column_dimensions[col[0].column_letter].width = min(max_len + 2, 40)

    wb.save(output_path)
    return output_path
