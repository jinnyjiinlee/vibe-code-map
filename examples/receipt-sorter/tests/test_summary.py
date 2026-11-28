from sorter.reader import Receipt
from sorter.summary import monthly_totals


def test_같은_달_같은_분류는_더한다():
    rs = [Receipt("2026-11-01", "a", 1000, "카페"), Receipt("2026-11-20", "b", 500, "카페")]
    assert monthly_totals(rs) == {"2026-11": {"카페": 1500}}


def test_달이_다르면_따로():
    rs = [Receipt("2026-11-01", "a", 1000, "카페"), Receipt("2026-12-01", "b", 500, "카페")]
    assert list(monthly_totals(rs)) == ["2026-11", "2026-12"]
