@echo off
chcp 65001 > nul
setlocal
cd /d "%~dp0"
title 전임자 AI - API 설정

echo ==========================================
echo    전임자 AI - API 키 / 모드 설정
echo ==========================================
echo   1. 실제 API 모드 - 팀 OpenAI 키 등록
echo   2. 모의 모드 - API 안 씀, 비용 0
echo.
choice /c 12 /m "번호를 고르세요"
if errorlevel 2 goto mock

set "KEY="
set /p "KEY=OpenAI API 키를 붙여넣고 Enter: "
if not defined KEY goto nokey
set "MODEL=gpt-5-mini"
set /p "MODEL=모델 이름 - 그냥 Enter 면 gpt-5-mini: "
(
echo OPENAI_API_KEY=%KEY%
echo OPENAI_MODEL=%MODEL%
echo OPENAI_REASONING_EFFORT=low
echo MOCK_LLM=0
) > .env
echo.
echo 저장했습니다. 실제 API 모드 / 모델 %MODEL%
echo 실행 중인 앱이 있으면 끄고 run_windows.bat 을 다시 실행하세요.
echo 주의: .env 파일은 GitHub 나 단톡방에 올리지 마세요.
pause
exit /b 0

:mock
set "KEY="
if exist ".env" for /f "tokens=1,* delims==" %%a in (.env) do if /i "%%a"=="OPENAI_API_KEY" set "KEY=%%b"
(
echo OPENAI_API_KEY=%KEY%
echo OPENAI_MODEL=gpt-5-mini
echo OPENAI_REASONING_EFFORT=low
echo MOCK_LLM=1
) > .env
echo 모의 모드로 바꿨습니다. 저장된 키는 그대로 남겨 두었습니다.
pause
exit /b 0

:nokey
echo 키가 입력되지 않아 아무것도 바꾸지 않았습니다.
pause
exit /b 1
