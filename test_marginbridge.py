import tempfile
import unittest
from pathlib import Path
from openpyxl import load_workbook
from marginbridge import report, read, calculate

sample = Path(__file__).with_name("sample.csv")
line = sample.read_text().splitlines()[1].split(",")


class Review(unittest.TestCase):
    def test_drivers(self):
        self.assertEqual(calculate(line)[1:], [1400000,1620000,400000,120000,60000,-120000,-120000,-40000,300000,-100000])

    def test_invalid_inputs(self):
        for i, value in [(0,"=NOW()"),(1,"-5"),(3,"2000"),(5,"1.5"),(7,"1000001")]:
            row = line.copy()
            row[i] = value
            with self.assertRaises(ValueError):
                calculate(row)

    def test_duplicate(self):
        with tempfile.TemporaryDirectory() as folder:
            src = Path(folder)/"dupe.csv"
            src.write_text(sample.read_text()+",".join(line))
            with self.assertRaises(ValueError):
                read(src)

    def test_zero(self):
        self.assertEqual(calculate(["Zero"]+["0"]*10)[1:], [0]*10)

    def test_product_totals(self):
        with tempfile.TemporaryDirectory() as folder:
            src = Path(folder)/"input.csv"
            out = Path(folder)/"output.xlsx"
            src.write_text(sample.read_text()+"Second,0,0,0,0,0,10,100,0,50,0")
            report(src,out)
            book = load_workbook(out)
            self.assertEqual(book["Profit review"]["B8"].value,300500)
            self.assertEqual(book["Profit review"]["B9"].value,0)
            self.assertEqual(book["By product"]["K4"].value,-99500)
            self.assertEqual(book["Input snapshot"]["A3"].value,"Second")
            book.close()
