from sorter.classify import classify


def test_카페_이름이면_카페():
    assert classify("스타벅스 성수점") == "카페"


def test_택시는_교통():
    assert classify("카카오택시") == "교통"


def test_모르는_가게는_기타():
    assert classify("꽃집") == "기타"
