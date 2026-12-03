"""전임자 AI — 담당자는 떠나도, 그 사람의 판단은 남긴다.
실행: streamlit run app.py
"""
from pathlib import Path

import pandas as pd
import streamlit as st

import ui_style as ui
from core import llm
from core.bot import ask
from core.cards import CARD_TYPES, extract_cards, find_gaps, render_handover
from core.loader import build_corpus, load_folder

ROOT = Path(__file__).resolve().parent
SAMPLE = ROOT / "data" / "sample"
KIND_KO = {"mail": "✉️ 메일", "chat": "💬 메신저", "doc": "📄 문서"}
SECTIONS = [
    ("지금 챙겨야 할 일", ["미결·약속", "진행 중 업무"]),
    ("결정 기록 — 무엇을, 왜", ["결정 기록"]),
    ("사람 지도", ["사람 지도"]),
    ("주의사항 · 사고 이력", ["주의·사고 이력"]),
    ("반복 일정", ["반복 일정"]),
]
EXAMPLES = [
    "12월 셋째 주에 대한금속 긴급 납품 요청이 오면?",
    "성진테크만 단가가 낮은 이유는?",
    "380만원짜리 발주, 팀장 승인 필요해?",
    "대한금속 대표이사 이름은?",
]

st.set_page_config(page_title="전임자 AI", page_icon="🗂️", layout="wide")
st.markdown(ui.CSS, unsafe_allow_html=True)
ss = st.session_state
ss.setdefault("chat", [])
ss.setdefault("pending_q", [])

# ---------------------------------------------------------------- 사이드바
with st.sidebar:
    st.markdown('<div class="side-brand">🗂️ 전임자 AI</div>'
                '<div class="side-tag">AI 인수인계 · 근거 기반 전임자 봇</div>', unsafe_allow_html=True)
    src = st.radio("자료 선택", ["샘플 — 가온테크 구매팀", "직접 업로드"])
    if src.startswith("샘플"):
        pieces = load_folder(SAMPLE)
        giver, taker = "김도윤 대리", "이하늘 주임"
    else:
        ups = st.file_uploader("메일(.eml) · 카톡 내보내기(.txt) · 문서(.txt/.md)",
                               type=["eml", "txt", "md"], accept_multiple_files=True)
        pieces = build_corpus([(u.name, u.getvalue()) for u in ups]) if ups else []
        giver = st.text_input("인계자 (떠나는 사람)", "")
        taker = st.text_input("인수자 (후임자)", "")

    u = llm.usage_summary()
    mode = "🧪 데모 모드 (API 미사용)" if llm.is_mock() else f"⚡ {llm.model_name()}"
    st.markdown(
        f'<div class="side-card"><div class="side-label">모델</div><b>{ui.e(mode)}</b></div>'
        f'<div class="side-card"><div class="side-label">API 사용량 · 이 PC</div>'
        f'호출 <b>{u["calls"]}</b>회<br>입력 {u["input"]:,} 토큰 (캐시 {u["cached"]:,})<br>출력 {u["output"]:,} 토큰</div>'
        f'<div class="side-card" style="opacity:.8">💡 팀 공용 $40 한도 — 반복 테스트는 mini/nano 모델로</div>',
        unsafe_allow_html=True)

by_id = {p.id: p for p in pieces}
from core.demo import is_sample  # noqa: E402

DEMO_NOTE = ""
if llm.is_mock():
    DEMO_NOTE = ('<div class="demo-note">🧪 데모 모드 — API 없이 동작 중입니다. '
                 + ("샘플 데이터는 자료를 읽고 미리 준비한 결과를 보여주며, 근거 인용은 실제 원문과 대조됩니다."
                    if pieces and is_sample(pieces) else
                    "올린 자료에서 키워드 규칙으로 문장을 골라 보여줍니다. 실제 API 모드에서는 AI가 내용을 이해해 정리합니다.")
                 + "</div>")
st.markdown(ui.hero(giver, taker, len(pieces), llm.is_mock(), llm.model_name()), unsafe_allow_html=True)


def show_source(pid: str):
    p = by_id.get(pid)
    if p:
        st.markdown(ui.paper(p), unsafe_allow_html=True)
    else:
        st.warning(f"{pid}: 존재하지 않는 ID")


tab_data, tab_doc, tab_bot, tab_gap = st.tabs(["📂  자료", "📄  인수인계서", "🤖  전임자 봇", "❓  빈칸 질문"])

# ---------------------------------------------------------------- ① 자료
with tab_data:
    if not pieces:
        st.markdown(ui.empty("📥", "자료를 올려주세요", "왼쪽에서 메일·카톡 내보내기·업무 문서를 업로드하면 ID가 붙어 정리됩니다."),
                    unsafe_allow_html=True)
    else:
        kinds = pd.Series([p.kind for p in pieces]).value_counts()
        dates = sorted(p.date[:10] for p in pieces if p.date)
        cols = st.columns(4)
        cols[0].markdown(ui.stat(int(kinds.get("mail", 0)), "메일"), unsafe_allow_html=True)
        cols[1].markdown(ui.stat(int(kinds.get("chat", 0)), "메신저 (하루 단위)"), unsafe_allow_html=True)
        cols[2].markdown(ui.stat(int(kinds.get("doc", 0)), "업무 문서"), unsafe_allow_html=True)
        cols[3].markdown(ui.stat(f"{dates[0][2:7].replace('-', '.')}~{dates[-1][2:7].replace('-', '.')}" if dates else "-", "자료 기간 (년.월)"),
                         unsafe_allow_html=True)

        st.markdown('<div class="section-title">자료 목록</div>', unsafe_allow_html=True)
        left, right = st.columns([3, 2], gap="large")
        with left:
            kind_pick = st.segmented_control("종류", ["전체", "✉️ 메일", "💬 메신저", "📄 문서"], default="전체",
                                             label_visibility="collapsed")
            rows = [p for p in pieces if kind_pick in (None, "전체") or KIND_KO[p.kind] == kind_pick]
            df = pd.DataFrame([{"ID": p.id, "종류": KIND_KO[p.kind], "날짜": p.date[:10],
                                "보낸사람 · 참여": p.sender.split("<")[0].strip(), "제목 · 방": p.title} for p in rows])
            event = st.dataframe(df, hide_index=True, height=430, on_select="rerun",
                                 selection_mode="single-row", key="data_table")
            sel = event.selection.rows if event else []
            st.caption("행을 클릭하면 오른쪽에 원문이 표시됩니다 · 전화번호·주민번호는 자동 마스킹")
        with right:
            pid = df.iloc[sel[0]]["ID"] if sel else (rows[0].id if rows else None)
            if pid:
                show_source(pid)

# ---------------------------------------------------------------- ②③ 인수인계서
with tab_doc:
    top_l, top_r = st.columns([3, 1])
    with top_l:
        st.markdown("#### 인수인계서 자동 생성")
        st.markdown('<div class="muted">자료 전체에서 업무 카드 6종을 뽑아 표준 양식으로 정리합니다. 모든 줄에 근거 ID가 붙습니다.</div>'
                    + DEMO_NOTE, unsafe_allow_html=True)
    with top_r:
        go = st.button("✨ 인수인계서 만들기" if "cards" not in ss else "↻ 다시 만들기",
                       type="primary", disabled=not pieces, width="stretch")
    if go:
        with st.spinner("자료 전체를 읽고 업무 카드를 뽑는 중... (30초~1분)"):
            try:
                ss["cards"] = extract_cards(pieces)
            except Exception as ex:
                st.error(f"생성 실패: {ex}")

    if "cards" not in ss:
        st.markdown(ui.empty("📄", "아직 만들어진 인수인계서가 없어요",
                             "버튼을 누르면 진행 중 업무 · 미결 약속 · 결정 이유 · 사람 지도 · 주의사항 · 반복 일정을 정리합니다."),
                    unsafe_allow_html=True)
    else:
        data = ss["cards"]
        cards = data.get("cards", [])
        counts = pd.Series([c["type"] for c in cards]).value_counts()
        chips = "".join(
            f'<span class="evid" style="background:color-mix(in srgb,{ui.TYPE_COLOR[t]} 12%,white);color:{ui.TYPE_COLOR[t]};'
            f'font-family:inherit;font-size:.8rem;padding:3px 10px">{ui.TYPE_ICON[t]} {t} {int(counts.get(t, 0))}</span>'
            for t in CARD_TYPES)
        st.markdown(f"<div style='margin:10px 0 4px'>{chips}</div>", unsafe_allow_html=True)

        left, right = st.columns([3, 2], gap="large")
        with left:
            st.markdown('<div class="section-title">업무 개요</div>'
                        f'<div class="overview">{ui.e(data.get("overview", ""))}</div>', unsafe_allow_html=True)
            for title, types in SECTIONS:
                rows = [c for t in types for c in cards if c["type"] == t]
                st.markdown(f'<div class="section-title">{title}<span class="count">{len(rows)}</span></div>',
                            unsafe_allow_html=True)
                html = "".join(ui.work_card(c) for c in rows) or '<div class="muted">해당 없음</div>'
                st.markdown(html, unsafe_allow_html=True)
        with right:
            md = render_handover(data, giver, taker)
            st.download_button("⬇️ 인수인계서 다운로드 (.md)", md, "인수인계서.md", width="stretch")
            bad = [c for c in cards if c.get("bad_ids")]
            if bad:
                st.warning(f"존재하지 않는 근거 ID를 쓴 카드 {len(bad)}개 — 해당 ID는 자동 제거됨")
            cited = sorted({i for c in cards for i in c["evidence_ids"]})
            if cited:
                st.markdown('<div class="section-title">근거 원문 확인</div>', unsafe_allow_html=True)
                pid = st.selectbox("근거 ID", cited, key="doc_src", label_visibility="collapsed")
                show_source(pid)

# ---------------------------------------------------------------- ④ 전임자 봇
with tab_bot:
    chat_col, side_col = st.columns([3, 1.2], gap="large")
    with side_col:
        st.markdown('<div class="section-title">📝 전임자 확인 필요</div>', unsafe_allow_html=True)
        if ss["pending_q"]:
            st.markdown("".join(f'<div class="pending">{ui.e(q)}</div>' for q in ss["pending_q"]),
                        unsafe_allow_html=True)
        else:
            st.markdown('<div class="muted">봇이 답하지 못한 질문을 여기에 모아 전임자에게 물어봅니다.</div>',
                        unsafe_allow_html=True)
        if ss["chat"] and st.button("대화 지우기", width="stretch"):
            ss["chat"] = []
            st.rerun()

    with chat_col:
        if DEMO_NOTE:
            st.markdown(DEMO_NOTE, unsafe_allow_html=True)
        queued = None
        if not ss["chat"]:
            st.markdown(ui.empty("🤖", "전임자에게 물어보듯 질문하세요",
                                 "모든 답에는 원문 인용이 붙고, 코드가 인용문을 원문과 대조해 ✅ / ⚠️ 를 표시합니다."),
                        unsafe_allow_html=True)
            ex_cols = st.columns(2)
            for i, ex in enumerate(EXAMPLES):
                if ex_cols[i % 2].button(ex, key=f"ex{i}", width="stretch", disabled=not pieces):
                    queued = ex

        for n, turn in enumerate(ss["chat"]):
            with st.chat_message("user", avatar="🙋"):
                st.markdown(turn["question"])
            with st.chat_message("assistant", avatar="🗂️"):
                if turn["status"] == "answered":
                    st.markdown(f'<div class="ans">{ui.e(turn["answer"])}</div>', unsafe_allow_html=True)
                else:
                    st.markdown(f'<div class="ans-warn">{ui.e(turn["answer"])}</div>', unsafe_allow_html=True)
                st.markdown("".join(ui.evidence(ev) for ev in turn["evidence"]), unsafe_allow_html=True)
                c1, c2 = st.columns([1, 1])
                if turn["evidence"]:
                    with c1.popover("📄 근거 원문 보기", width="stretch"):
                        for ev in turn["evidence"]:
                            show_source(ev.get("actual_id") or ev["id"])
                if turn["status"] != "answered":
                    if turn["status"] == "blocked" and turn["raw_answer"]:
                        with c1.popover("보류된 AI 원답", width="stretch"):
                            st.write(turn["raw_answer"])
                    registered = turn["followup_question"] in ss["pending_q"]
                    if c2.button("✔ 등록됨" if registered else "➕ 전임자 확인 질문으로 등록", key=f"reg_{n}",
                                 disabled=registered, width="stretch"):
                        ss["pending_q"].append(turn["followup_question"])
                        st.rerun()

    q = st.chat_input("후임자 질문을 입력하세요  (예: 필드메탈과 왜 거래를 안 해요?)", disabled=not pieces)
    q = q or queued
    if q:
        with chat_col, st.spinner("전임자 기록을 찾는 중..."):
            try:
                ss["chat"].append(ask(q, pieces))
            except Exception as ex:
                st.error(f"실패: {ex}")
        st.rerun()

# ---------------------------------------------------------------- ⑤ 빈칸 질문
with tab_gap:
    top_l, top_r = st.columns([3, 1])
    with top_l:
        st.markdown("#### 떠나기 전에 물어볼 빈칸")
        st.markdown('<div class="muted">\'결정은 있는데 이유가 없는 것\', \'언급은 있는데 결론이 없는 것\'을 찾아 '
                    '전임자에게 던질 질문 목록을 만듭니다.</div>' + DEMO_NOTE, unsafe_allow_html=True)
    with top_r:
        go_gap = st.button("🔍 빈칸 찾기", type="primary", disabled=not pieces, width="stretch")
    if go_gap:
        with st.spinner("자료의 빈칸을 찾는 중..."):
            try:
                ss["gaps"] = find_gaps(pieces)
            except Exception as ex:
                st.error(f"실패: {ex}")
    if "gaps" in ss:
        st.markdown("".join(ui.gap(i, g) for i, g in enumerate(ss["gaps"]["questions"], 1)),
                    unsafe_allow_html=True)
    elif not ss["pending_q"]:
        st.markdown(ui.empty("❓", "아직 찾은 빈칸이 없어요", "전임자가 '당연해서 말 안 한 것'을 찾아드립니다."),
                    unsafe_allow_html=True)
    if ss["pending_q"]:
        st.markdown('<div class="section-title">봇 대화에서 등록된 질문</div>', unsafe_allow_html=True)
        st.markdown("".join(f'<div class="pending">{ui.e(q)}</div>' for q in ss["pending_q"]),
                    unsafe_allow_html=True)
