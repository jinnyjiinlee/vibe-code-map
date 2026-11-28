"""카드사에서 받은 CSV 파일을 읽어 영수증 목록으로 만든다."""
import csv
from dataclasses import dataclass


@dataclass
class Receipt:
    date: str   # 2026-11-03
    shop: str
    amount: int
    category: str = ""


def read_receipts(path):
    with open(path, encoding="utf-8") as f:
        return [parse_row(row) for row in csv.DictReader(f)]


def parse_row(row):
    amount = int(row["금액"].replace(",", ""))
    return Receipt(date=row["날짜"], shop=row["가게"].strip(), amount=amount)
