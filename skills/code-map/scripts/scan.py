#!/usr/bin/env python3
"""1단계: 저장소를 읽어 Claude가 덩어리를 묶을 수 있게 요약을 보여 준다.

실행:  python3 scan.py <저장소 폴더> [-o 코드지도/scan.json]
출력:  화면에 요약 + scan.json(코드 본문은 빼고 목록·선만)
"""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import codescan  # noqa: E402

codescan.utf8_console()

ENTRY = ("main.", "index.", "app.", "App.", "page.", "layout.", "server.", "MainActivity.", "manage.", "cli.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("repo")
    ap.add_argument("-o", "--out")
    a = ap.parse_args()
    root = codescan.check_folder(a.repo)
    out = Path(a.out) if a.out else root / "코드지도" / "scan.json"
    s = codescan.scan(root)
    if not s["files"]:
        print(f"# {root.name} - 코드 파일을 하나도 못 찾았어요.")
        print("- 프로젝트 폴더가 맞나요? (코드가 든 폴더의 한 단계 위를 골랐을 수도 있어요)")
        print("- 읽는 파일: .py .js .ts .jsx .tsx .vue .svelte .kt .java .swift .go .rb .php .rs .dart .html .css")
        print("- node_modules·build·dist 같은 자동 생성 폴더는 일부러 건너뜁니다")
        sys.exit(3)
    files, edges = s["files"], s["edges"]
    main_f = [f for f in files if not f["test"]]
    tests = [f for f in files if f["test"]]
    deg_in, deg_out = Counter(), Counter()
    checks = {}
    for a_, b_ in edges:
        if files[a_]["test"]:
            checks.setdefault(a_, []).append(files[b_]["path"])
            continue
        if files[b_]["test"]:
            continue
        deg_out[a_] += 1
        deg_in[b_] += 1

    print(f"# {s['name']} - 코드 파일 {len(main_f)}개 · {sum(f['lines'] for f in main_f):,}줄 · "
          f"테스트 파일 {len(tests)}개 · 검사 {sum(f['tests'] for f in tests)}개 · 선 {sum(deg_out.values())}개")
    print("언어:", ", ".join(f"{k} {v}" for k, v in Counter(f["lang"] for f in main_f).most_common()))
    top = Counter(f["path"].split("/")[0] if "/" in f["path"] else "(맨 위)" for f in main_f)
    print("맨 위 폴더:", ", ".join(f"{k} {v}" for k, v in top.most_common(12)))
    print("\n## 시작점 후보(이름으로 추정)")
    for f in main_f:
        if f["name"].startswith(ENTRY):
            print(f"- {f['path']}")
    print("\n## 연결 많은 파일(부름 받는 수 / 부르는 수)")
    for f in sorted(main_f, key=lambda x: -(deg_in[x["id"]] + deg_out[x["id"]]))[:15]:
        print(f"- {f['path']}  ← {deg_in[f['id']]} / → {deg_out[f['id']]}  ({f['lines']}줄)")
    print("\n## 코드 파일 전체")
    for f in main_f:
        names = ", ".join(f["names"][:6])
        print(f"- {f['path']} ({f['lines']}줄){'  · ' + names if names else ''}")
    print("\n## 테스트 파일 → 검사하는 파일")
    for f in tests:
        print(f"- {f['path']} (검사 {f['tests']}개) → {', '.join(checks.get(f['id'], [])) or '(연결 못 찾음)'}")
    if not tests:
        print("- 없음. 「AI 코드 어떻게 믿나」 장면에 「검사가 아직 없다」고 솔직히 쓴다")
    if s["secrets"]:
        print("\n## 주의: 비밀 값처럼 보이는 줄 - HTML에선 자동으로 가린다")
        for h in s["secrets"][:20]:
            print(f"- {h['path']}:{h['line']}")
    sk = s["skipped"]
    if sk.get("encoding"):
        print("\n## 글자 방식을 몰라 못 읽은 파일:", ", ".join(sk["encoding"]))
    if sk["secret"] or sk["big"] or sk["many"]:
        print("\n## 건너뛴 파일")
        if sk["secret"]:
            print("- 비밀 파일이라 안 읽음:", ", ".join(sk["secret"]))
        if sk["big"]:
            print("- 너무 커서 뺌:", ", ".join(sk["big"]))
        if sk["many"]:
            print(f"- 파일이 많아 {sk['many']}개는 뺌(최대 {codescan.MAX_FILES}개)")

    out.parent.mkdir(parents=True, exist_ok=True)
    slim = {"name": s["name"], "edges": edges, "secrets": s["secrets"], "skipped": sk,
            "files": [{k: v for k, v in f.items() if k != "code"} for f in files]}
    out.write_text(json.dumps(slim, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\n저장: {out}")


if __name__ == "__main__":
    main()
