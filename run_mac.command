#!/bin/bash
# 전임자 AI - 자동 준비 및 실행 (Mac). Finder에서 더블클릭하거나 터미널에서 bash run_mac.command
cd "$(dirname "$0")" || exit 1
echo "=========================================="
echo "   전임자 AI - 자동 준비 및 실행"
echo "=========================================="

PY=""
for c in python3.12 python3.13 python3.11 python3.10 python3; do
  if command -v "$c" >/dev/null 2>&1 && "$c" -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" 2>/dev/null; then
    PY="$c"; break
  fi
done
if [ -z "$PY" ]; then
  echo "[!] Python 3.10 이상을 찾지 못했습니다."
  if command -v brew >/dev/null 2>&1; then
    read -r -p "Homebrew로 Python 3.12를 설치할까요? (y/n) " a
    if [ "$a" = "y" ]; then brew install python@3.12 && echo "설치 완료. 다시 실행하세요."; fi
  else
    echo "python.org 에서 설치 후 다시 실행하세요."; open "https://www.python.org/downloads/"
  fi
  read -r -p "Enter를 누르면 닫힙니다"; exit 1
fi
echo "[1/5] Python 확인 완료 ($($PY --version))"

if [ ! -x venv/bin/python ]; then
  echo "[2/5] 가상환경 만드는 중..."
  "$PY" -m venv venv || { echo "[!] 가상환경 생성 실패"; read -r; exit 1; }
fi
echo "[2/5] 가상환경 준비 완료"
VPY=venv/bin/python

if ! cmp -s requirements.txt venv/installed_requirements.txt; then
  echo "[3/5] 필요한 패키지 설치 중... (처음 한 번만, 1~3분)"
  "$VPY" -m pip install --disable-pip-version-check -q -r requirements.txt || { echo "[!] 패키지 설치 실패. 인터넷 연결 확인"; read -r; exit 1; }
  cp requirements.txt venv/installed_requirements.txt
fi
echo "[3/5] 패키지 준비 완료"

if [ ! -f .env ]; then
  printf "OPENAI_API_KEY=\nOPENAI_MODEL=gpt-5-mini\nOPENAI_REASONING_EFFORT=low\nMOCK_LLM=1\n" > .env
  echo "[4/5] 설정 파일 .env 생성 (모의 모드)"
else
  echo "[4/5] 설정 파일 .env 확인 완료"
fi
if grep -q "^MOCK_LLM=1" .env; then
  echo "      현재 모의 모드입니다. API 키를 쓰려면 set_key_mac.command 실행"
else
  echo "      실제 API 모드입니다. 팀 한도를 아껴 주세요"
fi

if [ ! -f "$HOME/.streamlit/credentials.toml" ]; then
  mkdir -p "$HOME/.streamlit"; printf '[general]\nemail = ""\n' > "$HOME/.streamlit/credentials.toml"
fi

echo "[5/5] 앱 실행 중... 잠시 후 브라우저가 열립니다 (종료: Ctrl + C)"
"$VPY" -m streamlit run app.py
