# 전임자 AI — "담당자는 떠나도, 그 사람의 판단은 남긴다."

전임자의 메일·메신저·문서를 읽어 **① 인수인계서를 자동으로 만들고 ② 근거를 붙여 답하는 전임자 봇**을 남긴다.
봇 답의 인용문은 코드로 원문과 대조해 ✅/⚠️를 표시하고, 근거가 없는 답은 출력하지 않는다.

## 가장 쉬운 실행: 더블클릭
| | Windows | Mac |
|---|---|---|
| 앱 실행 (필요한 설치 자동) | `run_windows.bat` | `run_mac.command` |
| API 키 등록 / 모의 모드 전환 | `set_key_windows.bat` | `set_key_mac.command` |

실행 파일이 Python 확인 → 가상환경 → 패키지 설치(바뀌었을 때만) → `.env` 생성(처음엔 모의 모드) → 앱 실행까지 알아서 한다.

## 직접 명령어로 실행
```bash
# 1) 설치 (Python 3.10 이상)
pip install -r requirements.txt

# 2) 키 설정: .env.example 을 복사해 .env 로 이름을 바꾸고 팀 키 입력
#    (.env 는 .gitignore 에 들어 있음 — 절대 GitHub에 올리지 말 것)

# 3) 화면 실행
streamlit run app.py
```
화면만 손볼 때는 `.env`에 `MOCK_LLM=1`로 두면 API를 부르지 않고 가짜 응답으로 동작한다 (비용 0).

## 폴더 구조
| 경로 | 내용 |
|---|---|
| `app.py` | Streamlit 화면 (자료 / 인수인계서 / 전임자 봇 / 빈칸 질문) |
| `core/loader.py` | ① 파일 읽기, ID 부여(M-/C-/D-), 전화번호·주민번호 마스킹. 카톡 PC·모바일 내보내기 형식 모두 지원 |
| `core/cards.py` | ② 업무 카드 6종 추출 → ③ 인수인계서 생성, ⑤ 빈칸 질문 |
| `core/bot.py` | ④ 전임자 봇 + **근거 검증**(인용문 문자열 대조) |
| `core/llm.py` | OpenAI 호출 (JSON 스키마 강제), 토큰 사용량 `usage_log.csv` 기록, 결과 캐시 |
| `prompts/*.md` | 프롬프트 — **5일차 개선은 여기만 고치면 됨** |
| `data/sample/` | 가상 데이터: 메일 50통(.eml), 카톡 3방, 문서 3개 |
| `data/answer_key.md` | 숨은 정보 12개 정답지 (봇에 넣지 않음) |
| `data/control_A4_인수인계서.md` | 대조군 A: 일부러 부실하게 쓴 A4 인수인계서 |
| `eval/quiz.json` | 퀴즈 20문제 + 채점 키워드 |
| `eval/run_eval.py` | 자동 평가 (정답률·환각률·근거 정확도) |
| `eval/make_charts.py` | 발표용 그래프 (개선 전후, 사람 실험 A/B/C) |
| `eval/human/` | 사람 실험용 퀴즈지·정답표·기록표 |
| `tools/` | 가상 데이터 원본과 생성 스크립트 (`python tools/build_data.py`) |

## 자동 평가 → 프롬프트 개선 루프 (5일차)
```bash
python eval/run_eval.py --label "v1 기본"
# eval/results/run_*.csv 를 열어 틀린 문제의 '봇답'과 '근거'를 확인 → prompts/bot_system.md 수정
python eval/run_eval.py --label "v2 최신규칙 강조"
python eval/make_charts.py        # chart_history.png
```
- 프롬프트가 같으면 결과가 캐시돼 API를 다시 부르지 않는다. 같은 프롬프트로 다시 돌려 편차를 보고 싶으면 `--no-cache`.
- 일부 문제만: `--only Q14,Q15`
- 채점은 키워드 방식이라 가끔 오판할 수 있음 → CSV를 눈으로 한 번 확인.

## 한도($40) 아끼기
- 자료 전체가 약 1.4만 자(한국어) → 봇 질문 1번에 입력 약 1만 토큰 수준. 자료를 프롬프트 앞부분(system)에 고정해 OpenAI 자동 프롬프트 캐시가 적용되게 해 두었다.
- 반복 테스트는 mini/nano 계열(`OPENAI_MODEL`). 사용량은 사이드바와 `usage_log.csv`에서 확인.
- 팀원이 따로 실행하면 사용량 로그도 각자 PC에 쌓이니 합산해서 볼 것.

## 사람 실험 (6일차)
1. 참가자 6명을 A·B·C에 2명씩 배정 (`eval/human/기록표.csv`에 이미 P1~P6 배정)
2. A: `data/control_A4_인수인계서.md`만 / B: `data/sample` 원본 전체(15분) / C: 앱 사용
3. `퀴즈지_참가자용.md`로 풀게 하고, `정답표_진행자용.md`로 채점해 기록표에 0/1과 걸린 초를 입력
4. `python eval/make_charts.py` → `chart_human.png`
