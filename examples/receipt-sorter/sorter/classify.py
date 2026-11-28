"""가게 이름을 보고 분류(카페·식비·교통…)를 붙인다."""
from .categories import RULES
from .config import UNKNOWN


def classify(shop):
    for name, words in RULES:
        if any(word in shop for word in words):
            return name
    return UNKNOWN


def classify_all(receipts):
    for r in receipts:
        r.category = classify(r.shop)
    return receipts
