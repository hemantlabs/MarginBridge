"""Build an offline operating profit review from paired plan and actual data."""
import argparse
import csv
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

FIELDS = ["units", "price", "discount", "unit_cost", "fixed"]
HEADER = ["product"] + [p + "_" + f for p in ("plan", "actual") for f in FIELDS]
DRIVERS = ["Volume", "List price", "Discount", "Unit cost", "Fixed cost"]


def calculate(row):
    if len(row) != len(HEADER):
        raise ValueError("Expected 11 columns")
    name = row[0].strip()
    if not name or len(name) > 48 or name[0] in "=+-@":
        raise ValueError("Invalid product name")
    if any(not v.isascii() or not v.isdigit() or len(v) > 9 for v in row[1:]):
        raise ValueError("Use nonnegative whole units and whole rupees")
    numbers = list(map(int, row[1:]))
    u, p, d, c, f, q, a, b, k, g = numbers
    if max(u,p,d,c,q,a,b,k) > 1000000 or d > p or b > a:
        raise ValueError("Units and per-unit values must be <= 1000000; discounts cannot exceed price")
    plan = u * (p-d-c) - f
    actual = q * (a-b-k) - g
    impacts = [(q-u)*(p-d-c), q*(a-p), q*(d-b), q*(c-k), f-g]
    if plan + sum(impacts) != actual:
        raise ArithmeticError("Unbalanced bridge")
    return [name, u*(p-d), q*(a-b), plan, *impacts, actual, actual-plan]


def read(path):
    with open(path, newline="", encoding="utf-8-sig") as stream:
        reader = csv.reader(stream)
        if next(reader, None) != HEADER:
            raise ValueError("Use the header in sample.csv")
        results, inputs, seen = [], [], set()
        for line, row in enumerate(reader, 2):
            if not row:
                continue
            try:
                result = calculate(row)
                key = result[0].casefold()
                if key in seen or key == "total":
                    raise ValueError("Duplicate or reserved product name")
                if len(results) >= 100:
                    raise ValueError("Maximum 100 products per report")
            except ValueError as exc:
                raise ValueError(f"Row {line}: {exc}") from exc
            seen.add(key)
            results.append(result)
            inputs.append([result[0], *map(int,row[1:])])
    if not results:
        raise ValueError("No product rows")
    return inputs, results


def report(source, destination):
    inputs, rows = read(source)
    totals = [sum(col) for col in list(zip(*rows))[1:]]
    book = Workbook()
    review = book.active
    review.title = "Profit review"
    review.append(["Operating profit", "INR", "Running profit"])
    review.append(["Plan", totals[2], totals[2]])
    running = totals[2]
    for driver, change in zip(DRIVERS, totals[3:8]):
        running += change
        review.append([driver, change, running])
    review.append(["Actual", totals[-2], running])
    review.append(["Unexplained residual", totals[-2]-running])
    review.append(["Net sales", "Plan", "Actual"])
    review.append(["Revenue after discount", totals[0], totals[1]])
    review.append(["Operating margin"] + [profit/sales if sales else "N/A"
        for profit,sales in zip([totals[2],totals[-2]],totals[:2])])
    detail = book.create_sheet("By product")
    detail.append(["Product","Plan sales","Actual sales","Plan profit",*DRIVERS,"Actual profit","Variance"])
    for row in rows:
        detail.append(row)
    detail.append(["Total",*totals])
    raw = book.create_sheet("Input snapshot")
    raw.append(HEADER)
    for row in inputs:
        raw.append(row)
    for sheet in book:
        sheet.freeze_panes = "B2"
        sheet.sheet_view.showGridLines = False
        for i in range(1,sheet.max_column+1):
            sheet.column_dimensions[get_column_letter(i)].width = 34 if i == 1 else 22
        for cells in sheet.rows:
            n = cells[0].row
            sheet.row_dimensions[n].height = 23
            header = n == 1 or sheet is review and n == 10
            highlight = sheet is detail and n == sheet.max_row or sheet is review and n == 8
            bg = "182D49" if header else "C5F2E2" if highlight else "EDF3FA" if n%2 == 0 else "FFFFFF"
            for cell in cells:
                cell.fill = PatternFill("solid", fgColor=bg)
                cell.font = Font(name="Calibri",bold=header or highlight,color="FFFFFF" if header else "182D49")
                cell.alignment = Alignment(vertical="center")
                cell.number_format = "0.0%" if sheet is review and n==12 else '#,##0;[Red](#,##0);0'
    detail.auto_filter.ref = f"A1:K{len(rows)+1}"
    book.save(destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.suffix.lower() != ".xlsx" or args.output.exists():
        parser.error("Choose a new .xlsx file")
    try:
        report(args.source, args.output)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
