#!/bin/bash
# 전임자 AI - API 키 / 모드 설정 (Mac)
cd "$(dirname "$0")" || exit 1
echo "1. 실제 API 모드 - 팀 OpenAI 키 등록"
echo "2. 모의 모드 - API 안 씀, 비용 0"
read -r -p "번호를 고르세요: " n
OLDKEY=$(grep "^OPENAI_API_KEY=" .env 2>/dev/null | cut -d= -f2-)
if [ "$n" = "1" ]; then
  read -r -p "OpenAI API 키를 붙여넣고 Enter: " KEY
  [ -z "$KEY" ] && { echo "키가 없어 바꾸지 않았습니다."; exit 1; }
  read -r -p "모델 이름 (그냥 Enter면 gpt-5-mini): " MODEL; MODEL=${MODEL:-gpt-5-mini}
  printf "OPENAI_API_KEY=%s\nOPENAI_MODEL=%s\nOPENAI_REASONING_EFFORT=low\nMOCK_LLM=0\n" "$KEY" "$MODEL" > .env
  echo "저장했습니다 (실제 API 모드 / $MODEL). 앱을 껐다가 다시 실행하세요."
  echo "주의: .env 파일은 GitHub나 단톡방에 올리지 마세요."
else
  printf "OPENAI_API_KEY=%s\nOPENAI_MODEL=gpt-5-mini\nOPENAI_REASONING_EFFORT=low\nMOCK_LLM=1\n" "$OLDKEY" > .env
  echo "모의 모드로 바꿨습니다. 저장된 키는 그대로 남겨 두었습니다."
fi
