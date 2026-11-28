"""합계를 사람이 읽을 보고서 글로 만든다."""
from .config import BIG_SPEND


def write_report(totals):
    lines = []
    for month, cats in totals.items():
        lines.append(f"[{month}] 합계 {sum(cats.values()):,}원")
        for cat, amount in sorted(cats.items(), key=lambda x: -x[1]):
            mark = "  (큰 지출)" if amount >= BIG_SPEND else ""
            lines.append(f"  - {cat}: {amount:,}원{mark}")
    return "\n".join(lines)
