@echo off
chcp 65001 > nul
setlocal
cd /d "%~dp0"
title 전임자 AI

echo ==========================================
echo    전임자 AI - 자동 준비 및 실행
echo ==========================================
echo.

rem ---------- 1. Python 3.10 이상 찾기 ----------
set "PY="
python -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>&1
if not errorlevel 1 set "PY=python"
if defined PY goto have_python
py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>&1
if not errorlevel 1 set "PY=py -3"
if defined PY goto have_python
goto no_python

:have_python
echo [1/5] Python 확인 완료

rem ---------- 2. 가상환경 ----------
if exist "venv\Scripts\python.exe" goto have_venv
echo [2/5] 가상환경 만드는 중...
%PY% -m venv venv
if errorlevel 1 goto fail_venv
:have_venv
echo [2/5] 가상환경 준비 완료
set "VPY=venv\Scripts\python.exe"

rem ---------- 3. 패키지: requirements.txt 가 바뀌었을 때만 설치 ----------
fc /b requirements.txt "venv\installed_requirements.txt" >nul 2>&1
if not errorlevel 1 goto have_pkgs
echo [3/5] 필요한 패키지 설치 중... 처음 한 번만, 1~3분 걸립니다
"%VPY%" -m pip install --disable-pip-version-check -q -r requirements.txt
if errorlevel 1 goto fail_pip
copy /y requirements.txt "venv\installed_requirements.txt" >nul
:have_pkgs
echo [3/5] 패키지 준비 완료

rem ---------- 4. 설정 파일 .env : 없으면 모의 모드로 생성 ----------
if exist ".env" goto have_env
(
echo OPENAI_API_KEY=
echo OPENAI_MODEL=gpt-5-mini
echo OPENAI_REASONING_EFFORT=low
echo MOCK_LLM=1
) > .env
echo [4/5] 설정 파일 .env 생성 - 모의 모드
goto env_done
:have_env
echo [4/5] 설정 파일 .env 확인 완료
:env_done
findstr /b /c:"MOCK_LLM=1" .env >nul 2>&1
if not errorlevel 1 (
  echo       현재 모의 모드입니다. API 키를 쓰려면 set_key_windows.bat 실행
) else (
  echo       실제 API 모드입니다. 팀 한도를 아껴 주세요
)

rem ---------- Streamlit 첫 실행 때 이메일 질문 건너뛰기 ----------
if not exist "%USERPROFILE%\.streamlit\credentials.toml" (
  mkdir "%USERPROFILE%\.streamlit" >nul 2>&1
  > "%USERPROFILE%\.streamlit\credentials.toml" echo [general]
  >> "%USERPROFILE%\.streamlit\credentials.toml" echo email = ""
)

rem ---------- 5. 실행 ----------
echo [5/5] 앱 실행 중... 잠시 후 브라우저가 열립니다
echo       종료하려면 이 창에서 Ctrl + C 를 누르거나 창을 닫으세요
echo.
"%VPY%" -m streamlit run app.py
pause
exit /b 0

:no_python
echo [!] Python 3.10 이상을 찾지 못했습니다.
where winget >nul 2>&1
if errorlevel 1 goto manual_python
choice /c YN /m "winget 으로 Python 3.12 를 자동 설치할까요"
if errorlevel 2 goto manual_python
winget install -e --id Python.Python.3.12 --scope user --accept-package-agreements --accept-source-agreements
echo.
echo 설치가 끝났습니다. 이 창을 닫고 run_windows.bat 을 다시 더블클릭하세요.
pause
exit /b 0

:manual_python
echo python.org 에서 Python 을 설치하세요. 설치 첫 화면의 "Add python.exe to PATH" 를 꼭 체크!
start "" https://www.python.org/downloads/
pause
exit /b 1

:fail_venv
echo [!] 가상환경을 만들지 못했습니다. 위 오류 메시지를 확인하세요.
pause
exit /b 1

:fail_pip
echo [!] 패키지 설치에 실패했습니다. 인터넷 연결을 확인하고 다시 실행하세요.
pause
exit /b 1
