#!/usr/bin/env python3
"""3단계: 저장소 + map.json(Claude가 쓴 설명) → 코드 지도 HTML 한 장.

실행:  python3 build.py <저장소 폴더> <map.json> [-o 코드지도/코드_지도.html]
인터넷 없이 열린다(외부 글꼴·CDN 없음). 코드는 HTML 안에 들어가고, 비밀 값처럼 보이는 줄은 가린다.
"""
import argparse
import fnmatch
import html as htmllib
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import codescan  # noqa: E402

codescan.utf8_console()

PALETTE = ["#2f6fdf", "#d97a00", "#0a8a63", "#6b4fd9", "#8a6d3b", "#3a8ab3", "#b33a3a", "#5b6470"]
TEMPLATE = HERE.parent / "assets" / "template.html"


def place(path, rules):
    if path in rules:
        return rules[path]
    for pat, v in rules.items():
        if any(ch in pat for ch in "*?[") and fnmatch.fnmatch(path, pat):
            return v
    return None


def left_out(sk):
    """지도에 일부러 안 넣은 파일 - 화면에 「뺀 파일 N개(이유)」로 보여 준다."""
    rows = []
    def add(paths, why, n=None):
        n = len(paths) if n is None else n
        if n:
            rows.append({"n": n, "why": why, "ex": [Path(x).name for x in paths[:4]]})
    add(sk.get("other", []), "코드가 아닌 파일(설명서·설정·그림)")
    add(sk.get("tool", []), "도구 설정 파일")
    add(sk.get("secret", []), "비밀 파일이라 안 읽음")
    add(sk.get("big", []), "너무 큰 파일")
    add(sk.get("encoding", []), "글자 방식을 몰라 못 읽음")
    add([], "public 폴더 안 화면 자료", sk.get("assets", 0))
    add([], "파일이 너무 많아 뺌", sk.get("many", 0))
    return rows


def set_show_names(files):
    """화면에 쓸 짧은 이름. 같은 이름(page.tsx 등)은 겹치지 않을 때까지 폴더를 앞에 붙인다."""
    for f in files:
        f["show"] = f["name"]
    for depth in range(2, 8):
        cnt = Counter(f["show"] for f in files)
        dup = [f for f in files if cnt[f["show"]] > 1]
        if not dup:
            break
        for f in dup:
            f["show"] = "/".join(f["path"].split("/")[-depth:])


def build(repo, mp):
    s = codescan.scan(repo)
    files, edges = s["files"], s["edges"]
    problems = []
    groups = mp.get("groups", [])
    notes = []
    if not groups:
        problems.append("덩어리(groups)가 하나도 없다 - 최소 1개")
        groups = [{"key": "all", "name": "전체"}]
    elif not 3 <= len(groups) <= 6:
        notes.append(f"덩어리가 {len(groups)}개 - 보통 3~6개가 보기 좋다(파일이 아주 적으면 1~2개도 괜찮다)")
    for k, g in enumerate(groups):
        if not re.fullmatch(r"[A-Za-z0-9_-]+", str(g.get("key", ""))):
            problems.append(f"덩어리 key는 영문·숫자·_·- 만: {g.get('key')!r}")
            g["key"] = f"g{k}"
        if not re.fullmatch(r"#[0-9a-fA-F]{3,8}", str(g.get("color", ""))):
            g["color"] = PALETTE[k % len(PALETTE)]
        g.setdefault("line", "")
    if not any(g.get("core") for g in groups):
        for g in groups[:3]:
            g["core"] = True
    gkeys = {g["key"] for g in groups}
    rules = mp.get("files", {})

    set_show_names(files)
    checks = {}
    for a, b in edges:
        if files[a]["test"] and not files[b]["test"]:
            checks.setdefault(a, []).append(b)
    # 코드 파일 먼저 덩어리를 정한다
    for f in files:
        if f["test"]:
            continue
        r = place(f["path"], rules)
        if not r or r.get("group") not in gkeys:
            problems.append(f"덩어리 없음: {f['path']}")
            r = {"group": groups[-1]["key"], "sub": "기타", "desc": ""}
        f.update(group=r["group"], sub=r.get("sub") or "기타", desc=r.get("desc", ""))
    # 테스트는 검사하는 코드 파일이 가장 많은 덩어리로
    for f in files:
        if not f["test"]:
            continue
        r = place(f["path"], rules) or {}
        tgt = [files[b] for b in checks.get(f["id"], [])]
        if r.get("group") in gkeys:
            g = r["group"]
        else:
            cnt = Counter(t["group"] for t in tgt)
            g = cnt.most_common(1)[0][0] if cnt else groups[0]["key"]
        what = ", ".join(t["show"] for t in tgt[:4]) + (" 외" if len(tgt) > 4 else "")
        f.update(group=g, sub="검사(테스트)",
                 desc=r.get("desc") or f"검사 {f['tests']}개" + (f" · 확인하는 파일: {what}" if what else ""))

    by_path = {f["path"]: f for f in files}
    flow = mp.get("flow", {"title": "", "steps": []})
    steps = []
    for st in flow.get("steps", []):
        f = by_path.get(st["file"])
        if not f:
            problems.append(f"흐름에 적은 파일이 없음: {st['file']}")
            continue
        steps.append({"i": f["id"], "cap": st.get("cap", ""), "sub": st.get("sub", "")})
    if len({x["i"] for x in steps}) != len(steps):
        problems.append("흐름에 같은 파일이 두 번 나옴 - 한 번씩만")

    # 줄 설명(notes): 코드 파일은 안 고치고, 코드 보기 창에만 붙인다
    line_notes = {}
    for path, items in (mp.get("notes") or {}).items():
        f = by_path.get(path)
        if not f:
            problems.append(f"줄 설명을 단 파일이 없음: {path}")
            continue
        ok = []
        for it in items:
            a_, b_ = int(it.get("from", 0)), int(it.get("to", it.get("from", 0)))
            if not (1 <= a_ <= b_ <= f["lines"]) or not it.get("say"):
                problems.append(f"줄 설명 범위가 이상함: {path} {a_}~{b_}줄 (파일은 {f['lines']}줄)")
                continue
            ok.append({"a": a_, "b": b_, "s": it["say"]})
        line_notes[f["id"]] = sorted(ok, key=lambda x: x["a"])

    main = [f for f in files if not f["test"]]
    tests = [f for f in files if f["test"]]
    main_edges = [(a, b) for a, b in edges if not files[a]["test"] and not files[b]["test"]]
    covered = {b for a, bs in checks.items() for b in bs}
    stats = {
        "files": len(main), "lines": sum(f["lines"] for f in main), "edges": len(main_edges),
        "testFiles": len(tests), "tests": sum(f["tests"] for f in tests),
        "covered": len(covered), "gcount": dict(Counter(f["group"] for f in main)),
        "gtests": {g: sum(f["tests"] for f in tests if f["group"] == g) for g in gkeys},
    }
    nodes = [{"i": f["id"], "n": f["show"], "p": f["path"], "g": f["group"], "sub": f["sub"], "d": f["desc"],
              "ln": f["lines"], "t": f["test"], "tc": f["tests"], "nt": line_notes.get(f["id"], []),
              "code": codescan.redact(f["code"])} for f in files]
    data = {
        "title": mp.get("title") or s["name"], "oneLiner": mp.get("oneLiner", ""),
        "groups": groups, "nodes": nodes, "edges": edges,
        "flow": {"title": flow.get("title", ""), "steps": steps, "end": flow.get("end", {})},
        "say": mp.get("say", {}), "trust": mp.get("trust", {}), "glossary": mp.get("glossary", []),
        "stats": stats, "left": left_out(s["skipped"]),
    }
    blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    html = TEMPLATE.read_text(encoding="utf-8").replace("{{TITLE}}", htmllib.escape(data["title"], quote=True))
    html = html.replace("/*__DATA__*/null", blob, 1)
    return html, stats, problems, s, notes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("repo")
    ap.add_argument("map")
    ap.add_argument("-o", "--out")
    a = ap.parse_args()
    root = codescan.check_folder(a.repo)
    out = Path(a.out) if a.out else root / "코드지도" / "코드_지도.html"
    try:
        mp = json.loads(Path(a.map).read_text(encoding="utf-8"))
    except FileNotFoundError:
        print(f"설명 파일(map.json)이 없어요: {a.map}")
        sys.exit(2)
    except json.JSONDecodeError as e:
        print(f"설명 파일(map.json) {e.lineno}번째 줄 근처 모양이 깨졌어요 - 쉼표·따옴표·괄호를 확인해 주세요.")
        sys.exit(2)
    html, stats, problems, s, notes = build(root, mp)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(f"저장: {out}")
    print(f"코드 파일 {stats['files']}개 · {stats['lines']:,}줄 · 선 {stats['edges']}개 · "
          f"테스트 파일 {stats['testFiles']}개 · 검사 {stats['tests']}개 · 검사가 닿는 파일 {stats['covered']}개")
    if s["secrets"]:
        print(f"비밀 값처럼 보이는 줄 {len(s['secrets'])}곳은 HTML에서 가렸다")
    for n in notes:
        print("참고:", n)
    if problems:
        print("\n고칠 것:")
        for p in problems:
            print("-", p)
        sys.exit(1)


if __name__ == "__main__":
    main()
