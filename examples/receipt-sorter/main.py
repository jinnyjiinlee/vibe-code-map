"""영수증 정리 자동화 - 카드 영수증 CSV를 읽어 분류하고 월별 보고서를 만든다.

실행: python3 main.py data/receipts.csv
"""
import sys

from sorter.reader import read_receipts
from sorter.classify import classify_all
from sorter.summary import monthly_totals
from sorter.report import write_report


def main(path):
    receipts = read_receipts(path)
    sorted_receipts = classify_all(receipts)
    totals = monthly_totals(sorted_receipts)
    print(write_report(totals))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "data/receipts.csv")
