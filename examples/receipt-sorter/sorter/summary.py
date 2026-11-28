"""월별·분류별로 금액을 더한다."""
from collections import defaultdict


def monthly_totals(receipts):
    totals = defaultdict(lambda: defaultdict(int))
    for r in receipts:
        month = r.date[:7]
        totals[month][r.category] += r.amount
    return {m: dict(c) for m, c in sorted(totals.items())}
