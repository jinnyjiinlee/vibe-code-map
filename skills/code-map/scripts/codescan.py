"""코드 지도용 저장소 읽기 - 파일 목록·줄 수·검사(테스트)·「누가 누구를 부르나」 선.

scan.py 와 build.py 가 같이 쓴다. 외부 패키지 없이 파이썬 표준 라이브러리만 쓴다.
"""
import re
from pathlib import Path

SKIP_DIRS = {
    ".git", "node_modules", "dist", "build", "out", ".next", ".nuxt", ".svelte-kit", ".venv", "venv", "env",
    "__pycache__", ".gradle", ".idea", ".vscode", "coverage", "target", "Pods", ".dart_tool", "vendor",
    ".turbo", ".cache", ".vercel", ".expo", "코드지도", "code-map-out", ".pytest_cache", ".mypy_cache",
    "DerivedData", ".parcel-cache", "storybook-static",
}
LANG = {
    ".py": "py", ".js": "js", ".mjs": "js", ".cjs": "js", ".jsx": "js", ".ts": "js", ".tsx": "js",
    ".vue": "js", ".svelte": "js", ".astro": "js",
    ".kt": "jvm", ".java": "jvm", ".swift": "jvm", ".cs": "jvm", ".dart": "jvm", ".scala": "jvm",
    ".go": "go", ".rb": "rb", ".php": "php", ".rs": "rs",
    ".html": "web", ".css": "web", ".scss": "web",
}
# 비밀이 들어 있을 법한 파일은 아예 읽지 않는다
SECRET_FILE = re.compile(r"(^\.env|\.pem$|\.key$|\.p12$|\.keystore$|\.jks$|secret|credential|"
                         r"google-services\.json$|GoogleService-Info\.plist$|local\.properties$)", re.I)
SKIP_FILE = re.compile(r"(\.min\.(js|css)$|\.d\.ts$|-lock\.|\.lock$|\.config\.(js|ts|mjs|cjs)$|"
                       r"^(vite|next|tailwind|postcss|eslint|babel|jest|vitest|webpack)\.)", re.I)
# 코드 안 비밀 값 - 찾으면 HTML에 넣을 때 가린다
SECRET_VALUE = re.compile(
    r"(sk-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|gh[pousr]_[A-Za-z0-9]{30,}|AIza[0-9A-Za-z_-]{30,}|"
    r"xox[abpr]-[A-Za-z0-9-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|"
    r"(?i:(?:api[_-]?key|secret|password|passwd|token)\s*[:=]\s*['\"][^'\"\s]{8,}['\"]))")
MAX_BYTES = 150_000
MAX_FILES = 600

TEST_PATH = re.compile(r"(^|/)(tests?|__tests__|spec|specs|androidTest|testDebug)(/|$)|"
                       r"(^|/)test_[^/]+\.py$|_test\.(py|go)$|\.(test|spec)\.[jt]sx?$|Tests?\.(kt|java|swift|cs)$")
TEST_COUNT = {
    "py": re.compile(r"^\s*(?:async\s+)?def test_\w+", re.M),
    "js": re.compile(r"(?<![\w.])(?:it|test)(?:\.each\([^)]*\))?\s*\(\s*['\"`]", re.M),
    "jvm": re.compile(r"@Test\b|^\s*func test\w+\s*\(", re.M),
    "go": re.compile(r"^func Test\w+\s*\(", re.M),
    "rb": re.compile(r"^\s*(?:it|test)\s+['\"]", re.M),
    "php": re.compile(r"function test\w+\s*\(", re.M),
    "rs": re.compile(r"#\[test\]", re.M),
}
DECL = {
    "py": re.compile(r"^(?:(?:async\s+)?(?:def|class)\s+([A-Za-z_]\w*)|([A-Z][A-Z0-9_]+)\s*(?::[^=\n]+)?=)", re.M),
    "js": re.compile(r"^(?:export\s+)?(?:default\s+)?(?:async\s+)?(?:function\*?|class|const|let|var|interface|type|enum)\s+([A-Za-z_$][\w$]*)", re.M),
    "jvm": re.compile(r"^\s{0,4}(?:(?:public|private|protected|internal|static|final|data|sealed|enum|abstract|open|"
                      r"inline|value|override|suspend|fileprivate|struct|actor|record|partial|async)\s+)*"
                      r"(?:class|object|interface|fun|val|var|struct|enum|protocol|func|typealias|record|actor)\s+"
                      r"(?:<[^>]+>\s*)?(?:[A-Za-z_.]+\.)?([A-Za-z_]\w*)", re.M),
    "go": re.compile(r"^(?:func\s+(?:\([^)]*\)\s*)?|type\s+)([A-Za-z_]\w*)", re.M),
    "rb": re.compile(r"^\s{0,2}(?:class|module|def)\s+(?:self\.)?([A-Za-z_]\w*)", re.M),
    "php": re.compile(r"^\s{0,4}(?:(?:abstract|final|public|private|protected|static)\s+)*(?:class|function|interface|trait)\s+([A-Za-z_]\w*)", re.M),
    "rs": re.compile(r"^\s{0,4}(?:pub(?:\([^)]*\))?\s+)?(?:fn|struct|enum|trait|type|const|static)\s+([A-Za-z_]\w*)", re.M),
}
JS_IMPORT = re.compile(r"(?:\bfrom\s*|\bimport\s*\(?\s*|\brequire\s*\(\s*)['\"]([.@~/][^'\"]+)['\"]")
WEB_REF = re.compile(r"(?:\bsrc|\bhref)\s*=\s*['\"]([^'\":#?]+)['\"]|@import\s+(?:url\()?['\"]([^'\"]+)['\"]")
PY_FROM = re.compile(r"^[ \t]*from[ \t]+(\.*)([\w.]*)[ \t]+import[ \t]+(\([^)]*\)|[^\n#]+)", re.M)
PY_IMPORT = re.compile(r"^\s*import\s+([\w.]+(?:\s*,\s*[\w.]+)*)", re.M)
JS_EXT = ["", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".vue", ".svelte", "/index.ts", "/index.tsx", "/index.js", "/index.jsx"]


def read_text(p):
    """UTF-8(BOM 포함) → 윈도우 한글(cp949) 순서로 읽어 본다. 줄 끝은 \n 으로 맞춘다."""
    raw = p.read_bytes()
    if b"\x00" in raw[:4000]:
        return None
    for enc in ("utf-8-sig", "cp949"):
        try:
            return raw.decode(enc).replace("\r\n", "\n").replace("\r", "\n")
        except UnicodeDecodeError:
            pass
    return None


def utf8_console():
    """윈도우 콘솔에서 한글이 깨지지 않게 출력을 UTF-8로."""
    import sys
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass


def check_folder(root):
    """없는 폴더·파일을 주면 쉬운 말로 알리고 멈춘다."""
    import sys
    p = Path(root).expanduser()
    if not p.is_dir():
        print(f"폴더를 찾을 수 없어요: {root}\n프로젝트 폴더 경로가 맞는지 확인해 주세요.")
        sys.exit(2)
    return p.resolve()


def is_test(rel):
    return bool(TEST_PATH.search(rel))


def collect(root):
    """저장소 안 코드 파일을 읽는다. 비밀 파일·큰 파일·빌드 결과물은 건너뛴다."""
    root = Path(root).resolve()
    files, skipped = [], {"secret": [], "big": [], "many": 0, "other": [], "tool": []}
    for p in sorted(root.rglob("*")):
        rel_parts = p.relative_to(root).parts
        if any(part in SKIP_DIRS or (part.startswith(".") and part not in (".",)) for part in rel_parts[:-1]):
            continue
        if p.is_symlink() or not p.is_file():
            continue
        if not p.resolve().is_relative_to(root):
            continue
        rel = p.relative_to(root).as_posix()
        if SECRET_FILE.search(p.name):
            skipped["secret"].append(rel)
            continue
        if p.suffix.lower() not in LANG:
            if not p.name.startswith("."):
                skipped["other"].append(rel)  # 설명·설정·그림 등 코드가 아닌 파일
            continue
        if SKIP_FILE.search(p.name):
            skipped["tool"].append(rel)  # 도구 설정 파일(vite.config.js 등)
            continue
        if p.stat().st_size > MAX_BYTES:
            skipped["big"].append(rel)
            continue
        if len(files) >= MAX_FILES:
            skipped["many"] += 1
            continue
        code = read_text(p)
        if code is None:
            skipped.setdefault("encoding", []).append(rel)
            continue
        if not code.strip():
            continue  # 빈 파일(빈 __init__.py 등)은 지도에 안 넣는다
        lang = LANG[p.suffix.lower()]
        test = is_test(rel)
        files.append({
            "id": len(files), "path": rel, "name": p.name, "lang": lang, "test": test,
            "lines": code.count("\n") + (0 if code.endswith("\n") else 1),
            "tests": len(TEST_COUNT.get(lang, re.compile(r"$^")).findall(code)) if test else 0,
            "code": code,
        })
    # 앱 코드(src·app 폴더)가 따로 있으면 public·static 안 HTML·CSS는 「코드」가 아니라 자료로 본다
    if any(f["path"].startswith(("src/", "app/", "lib/")) for f in files):
        before = len(files)
        files = [f for f in files if not (f["lang"] == "web" and f["path"].split("/")[0] in ("public", "static"))]
        skipped["assets"] = before - len(files)
        for k, f in enumerate(files):
            f["id"] = k
    for f in files:
        found = DECL.get(f["lang"], re.compile(r"$^")).findall(f["code"])
        found = [x if isinstance(x, str) else next((y for y in x if y), "") for x in found]
        f["names"] = sorted({n for n in found if len(n) > 2})
    return files, skipped


def find_secrets(files):
    hits = []
    for f in files:
        for k, line in enumerate(f["code"].split("\n"), 1):
            if SECRET_VALUE.search(line):
                hits.append({"path": f["path"], "line": k})
    return hits


def redact(code):
    return SECRET_VALUE.sub("«비밀 값 가림»", code)


def _strip_comments(code, lang):
    if lang == "py" or lang == "rb":
        return re.sub(r"#.*", "", code)
    return re.sub(r"//[^\n]*|/\*.*?\*/", "", code, flags=re.S)


def _resolve_js(src, spec, by_path):
    base = Path(src).parent
    cands = []
    if spec.startswith("."):
        cands.append((base / spec).as_posix())
    elif spec.startswith(("@/", "~/")):
        cands += ["src/" + spec[2:], spec[2:]]
    elif spec.startswith("/"):
        cands.append(spec[1:])
    else:
        return None
    for c in cands:
        c = _norm(c)
        for ext in JS_EXT:
            if c + ext in by_path:
                return by_path[c + ext]
    return None


def _norm(p):
    out = []
    for part in p.split("/"):
        if part in ("", "."):
            continue
        if part == "..":
            if out:
                out.pop()
        else:
            out.append(part)
    return "/".join(out)


def _py_modules(files):
    """dotted 모듈 이름(뒤쪽 일부만 맞아도 됨) → 파일 번호"""
    mods = {}
    for f in files:
        if f["lang"] != "py":
            continue
        parts = f["path"][:-3].split("/")
        if parts[-1] == "__init__":
            parts = parts[:-1]
        for k in range(len(parts)):
            mods.setdefault(".".join(parts[k:]), f["id"])
    return mods


def find_edges(files):
    """A의 코드가 B를 불러 쓰면 (A, B). 테스트 파일에서 나가는 선도 포함(무엇을 검사하는지 알려고)."""
    by_path = {f["path"]: f["id"] for f in files}
    py_mods = _py_modules(files)
    edges = set()
    name_owner = {}
    for f in files:
        if f["test"] or f["lang"] in ("js", "py", "web"):
            continue
        for n in f["names"]:
            if len(n) > 3:
                name_owner.setdefault((f["lang"], n), set()).add(f["id"])
    for f in files:
        code, lang, fid = f["code"], f["lang"], f["id"]
        if lang == "js":
            for spec in JS_IMPORT.findall(code):
                t = _resolve_js(f["path"], spec, by_path)
                if t is not None and t != fid:
                    edges.add((fid, t))
        if lang == "web" or f["path"].endswith((".vue", ".svelte", ".astro")):
            for a, b in WEB_REF.findall(code):
                spec = a or b
                if spec.startswith(("http", "data:", "mailto:")):
                    continue
                c = _norm(spec[1:] if spec.startswith("/") else (Path(f["path"]).parent / spec).as_posix())
                if c in by_path and by_path[c] != fid:
                    edges.add((fid, by_path[c]))
        if lang == "py":
            pkg = Path(f["path"]).parent.as_posix().replace("/", ".")
            pkg = "" if pkg == "." else pkg
            targets = []
            for dots, mod, names in PY_FROM.findall(code):
                if dots:
                    up = pkg.split(".") if pkg else []
                    up = up[: len(up) - (len(dots) - 1)] if len(dots) > 1 else up
                    mod = ".".join([x for x in up + ([mod] if mod else []) if x])
                targets.append(mod)
                names = names.strip("()")
                targets += [f"{mod}.{n.split()[0]}" if mod else n.split()[0] for n in names.split(",") if n.strip()]
            for group in PY_IMPORT.findall(code):
                targets += [m.strip() for m in group.split(",")]
            for t in targets:
                if t in py_mods and py_mods[t] != fid:
                    edges.add((fid, py_mods[t]))
        if lang not in ("js", "py", "web"):
            body = re.sub(r"^\s*(@\w+\s+)?(import|package|using|use) .*$", "", code, flags=re.M)
            body = _strip_comments(body, lang)
            words = set(re.findall(r"[A-Za-z_]\w{3,}", body))
            for (l2, n), owners in name_owner.items():
                if l2 == lang and n in words and fid not in owners:
                    edges.update((fid, o) for o in owners)
    return sorted(edges)


def scan(root):
    files, skipped = collect(root)
    edges = find_edges(files)
    return {"name": Path(root).resolve().name, "files": files, "edges": edges,
            "secrets": find_secrets(files), "skipped": skipped}
