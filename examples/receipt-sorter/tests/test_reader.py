from sorter.reader import parse_row


def test_쉼표_있는_금액도_숫자로():
    r = parse_row({"날짜": "2026-11-03", "가게": " 동네김밥 ", "금액": "4,500"})
    assert r.amount == 4500 and r.shop == "동네김밥"
