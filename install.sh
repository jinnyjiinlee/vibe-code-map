#!/bin/sh
# 코드 지도 스킬 설치 - 이 저장소의 skills/code-map 을 ~/.claude/skills/code-map 으로 복사한다.
# 이미 있으면 새 버전으로 바꾼다. 다른 스킬은 건드리지 않는다.
set -e
DEST="$HOME/.claude/skills/code-map"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
curl -fsSL https://github.com/jinnyjiinlee/vibe-code-map/archive/refs/heads/main.tar.gz | tar -xz -C "$TMP"
mkdir -p "$HOME/.claude/skills"
rm -rf "$DEST"
cp -R "$TMP"/vibe-code-map-main/skills/code-map "$DEST"
echo "설치 끝: $DEST"
echo "Claude Code를 새로 열고 프로젝트 폴더에서 「코드 지도 만들어 줘」라고 말하세요."
