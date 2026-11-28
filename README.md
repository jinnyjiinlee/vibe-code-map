# 코드 지도 (vibe-code-map)

**AI랑 만든 내 앱, 코드가 어떻게 생겼는지 그림 한 장으로 보여 주는 Claude Code 스킬.**

바이브 코딩으로 앱은 만들었는데 코드는 한 줄도 못 읽겠다면, Claude Code에 이렇게만 말하면 된다.

> 코드 지도 만들어 줘

그러면 Claude가 내 프로젝트의 코드를 읽고, 파일 한 장짜리 설명 화면(HTML)을 만들어 준다. 더블클릭하면 브라우저로 열린다.

![덩어리 장면](docs/screenshots/1-groups.png)

## 무엇을 보여 주나

| 장면 | 보여 주는 것 |
|---|---|
| 1. 덩어리 | 파일 수십 개를 하는 일로 3~6개 덩어리로 묶는다. 이름은 「화면·두뇌·수첩」처럼 쉬운 말 |
| 2. 흐름 따라가기 | 버튼 한 번이 어떤 파일을 어떤 순서로 지나가는지 빛나는 점으로 따라간다 |
| 3. 어떻게 믿나 | AI가 짠 코드를 다 읽지 않고도 믿을 수 있는 근거 - 검사(테스트)가 어느 파일을 지키는지 |
| 4. 전체 지도 | 점 하나 = 파일 하나, 선 = 「이 파일이 저 파일을 부른다」. 점을 누르면 실제 코드가 열린다 |

장면마다 **「이 장면에서 할 말」 한 문장**이 같이 떠서, 발표·면접·심사 자리에서 그대로 설명할 수 있다. `H` 키로 가리면 화면만 남는다.

**발표할 때** - `F` 전체 화면(위 막대도 사라진다) · `→`·`Space`·발표용 리모컨으로 한 장씩 · `1`~`4` 장면 바로 가기 · `H` 「할 말」 가리기. 연습할 땐 할 말을 켜 두고, 청중 앞에선 `H`로 가린다. 화살표를 누르면 자동 재생은 멈춘다.

「지도로 보기」 탭에서는 덩어리별 파일 목록과 한 줄 설명, 검사 표, 어려운 말 풀이를 글로 볼 수 있다.

| 흐름 따라가기 | 어떻게 믿나 |
|---|---|
| ![흐름](docs/screenshots/2-flow.png) | ![검사](docs/screenshots/3-trust.png) |
| **전체 지도** | **지도로 보기 + 코드 열기** |
| ![전체 지도](docs/screenshots/4-map.png) | ![코드](docs/screenshots/5-code.png) |

직접 열어 보기: [examples/lunch-picker-map/코드_지도.html](examples/lunch-picker-map/코드_지도.html) (내려받아 브라우저로 열기)

## 시작하기 (3단계)

**1. 설치 - Claude에게 부탁하기.** Claude Code를 열고 아래 문장을 그대로 붙여 넣는다.

```text
이 스킬 설치해 줘: https://github.com/jinnyjiinlee/vibe-code-map
```

Claude가 알아서 내려받아 제자리(`~/.claude/skills/code-map`)에 넣어 준다. 중간에 「실행해도 될까요?」라고 물으면 허용을 누른다.

**2. Claude Code를 껐다 켠다.** 새로 연 창부터 스킬이 보인다.

**3. 내 프로젝트 폴더를 열고 말한다.**

```text
코드 지도 만들어 줘
```

1~3분 뒤 프로젝트 안에 `코드지도/코드_지도.html`이 생기고 브라우저로 열린다.

<details>
<summary>손으로 설치하고 싶다면</summary>

- 맥 터미널에 한 줄: `curl -fsSL https://raw.githubusercontent.com/jinnyjiinlee/vibe-code-map/main/install.sh | sh`
- 또는 이 페이지 초록색 **Code** 버튼 → **Download ZIP** → 압축 풀기 → 안의 `skills/code-map` 폴더를 `~/.claude/skills/` 안에 복사
  - `~/.claude`는 숨김 폴더다. 맥 Finder에서 `Cmd + Shift + G`를 누르고 `~/.claude/skills`를 입력하면 열린다. 폴더가 없으면 만든다
  - 윈도우는 파일 탐색기 주소창에 `%USERPROFILE%\.claude\skills`를 입력하면 열린다

</details>

<details>
<summary>윈도우에서 쓴다면</summary>

- 설치는 위 1번처럼 Claude에게 부탁하는 게 가장 쉽다
- 파이썬이 없으면 [python.org](https://www.python.org/downloads/)에서 받는다. 설치 첫 화면 아래 **Add python.exe to PATH**에 체크
- 한글 파일 이름·윈도우 메모장으로 저장한 코드(한글 인코딩)도 그대로 읽는다

</details>

## 안심해도 되는 것

- **내 코드는 건드리지 않는다.** 읽기만 한다. 새로 생기는 건 프로젝트 안 `코드지도` 폴더 하나뿐이고, 지우면 처음 상태 그대로다
- **터미널을 몰라도 된다.** 명령은 Claude가 친다. 중간에 「`python3 ... scan.py` 실행해도 될까요?」 같은 질문이 2번(코드 읽기·화면 만들기) 뜨는데, 둘 다 허용을 눌러도 된다
- **결과 파일은 인터넷 없이 열린다.** 만든 HTML은 내 컴퓨터에만 생기고, 어디에도 저절로 올라가지 않는다
- **처음 한 번 「개발자 도구를 설치할까요?」 창이 뜰 수 있다** (파이썬이 없는 맥). 「설치」를 누르고 몇 분 기다린 뒤 다시 「코드 지도 만들어 줘」라고 하면 된다

## 필요한 것

- [Claude Code](https://claude.com/claude-code)
- 파이썬 3.9 이상 (맥에는 대부분 이미 있다) - 추가로 설치할 것은 없다
- 맥·윈도우·리눅스 모두 된다
- 인터넷 없이 열리는 HTML이라 받는 사람도 아무것도 깔 필요 없다

## 어떤 프로젝트에 되나

JavaScript·TypeScript(React·Next.js·Vue 등), Python, Kotlin·Java, Swift, Go, Ruby, PHP, Rust, Dart, HTML·CSS.
파일 600개까지 읽는다. 아주 큰 프로젝트는 Claude에게 「src 폴더만」처럼 범위를 말해 주면 된다.

## 자주 묻는 것

**코드를 고쳤는데 지도도 바뀌나?** - 「코드 지도 다시 만들어 줘」라고 하면 줄 수와 코드가 새로 들어간다. 덩어리 설명은 `코드지도/map.json`에 남아 있어 그대로 쓴다.

**비밀번호나 API 키가 들어가지 않나?** - `.env`·키 파일은 아예 읽지 않고, 코드 안에서 키처럼 보이는 값은 「비밀 값 가림」으로 바꿔 넣는다. 그래도 HTML에는 코드 전문이 들어가니, 밖에 공유하기 전에 한 번 열어 보자.

**`코드지도` 폴더를 깃에 올리기 싫으면?** - `.gitignore`에 `코드지도/` 한 줄을 넣는다.

**설명이 틀렸으면?** - 「○○ 파일 설명 고쳐 줘」라고 하거나 `코드지도/map.json`을 직접 고치고 다시 만들어 달라고 하면 된다.

## 폴더 안내

```
skills/code-map/          스킬 본체 (이 폴더를 복사)
  SKILL.md                Claude가 따르는 순서
  scripts/scan.py         1단계 - 프로젝트 코드 읽기
  scripts/build.py        3단계 - HTML 만들기
  assets/template.html    결과물 모양
  references/map-guide.md 설명 파일(map.json) 쓰는 법
examples/lunch-picker/    예시 앱 - 점심 메뉴 골라 주기 (검사 11개)
examples/lunch-picker-map/ 예시 앱으로 만든 코드 지도
```

## 라이선스

MIT - 자유롭게 쓰고 고치고 나눠도 된다. [LICENSE](LICENSE)
