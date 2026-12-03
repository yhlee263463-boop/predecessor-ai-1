"""화면 디자인: CSS와 HTML 조각 (app.py에서 사용)"""
from html import escape

TYPE_COLOR = {
    "미결·약속": "#E8590C",
    "진행 중 업무": "#3B5BDB",
    "결정 기록": "#7048E8",
    "사람 지도": "#0C8599",
    "주의·사고 이력": "#E03131",
    "반복 일정": "#2F9E44",
}
TYPE_ICON = {
    "미결·약속": "⏳", "진행 중 업무": "🔄", "결정 기록": "🧭",
    "사람 지도": "👥", "주의·사고 이력": "🚨", "반복 일정": "📅",
}

CSS = """
<style>
@import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css');
html, body, [class*="css"], .stMarkdown, .stTextInput, button, input, textarea {
  font-family: 'Pretendard', -apple-system, 'Malgun Gothic', sans-serif !important;
}
.block-container { padding-top: 3.4rem; max-width: 1180px; }
h1, h2, h3 { letter-spacing: -0.02em; }

/* ---------- 사이드바 ---------- */
[data-testid="stSidebar"] { background: #1F2A37; }
[data-testid="stSidebar"] * { color: #E9ECEF !important; }
[data-testid="stSidebar"] .stRadio label p { font-size: 0.92rem; }
[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] { background: #2B3846; border-color: #4A5868; }
[data-testid="stSidebar"] input { background: #2B3846 !important; }
.side-brand { font-size: 1.35rem; font-weight: 800; letter-spacing: -0.03em; margin-bottom: 2px; }
.side-tag { font-size: 0.82rem; opacity: .7; margin-bottom: 18px; }
.side-card { background: #2B3846; border-radius: 12px; padding: 12px 14px; margin-top: 10px; font-size: 0.83rem; line-height: 1.6; }
.side-card b { font-size: 0.95rem; }
.side-label { font-size: 0.72rem; text-transform: uppercase; letter-spacing: .08em; opacity: .55; }

/* ---------- 히어로 ---------- */
.hero { background: linear-gradient(120deg, #1F2A37 0%, #2D3E63 60%, #3B5BDB 130%);
        border-radius: 20px; padding: 28px 32px; color: #fff; margin-bottom: 18px;
        box-shadow: 0 10px 30px rgba(31,42,55,.18); }
.hero h1 { color: #fff; font-size: 1.9rem; font-weight: 800; margin: 0 0 4px 0; padding: 0; }
.hero p { margin: 0; opacity: .82; font-size: 1.02rem; }
.hero .chips { margin-top: 16px; display: flex; gap: 8px; flex-wrap: wrap; }
.hero .chip { background: rgba(255,255,255,.13); border: 1px solid rgba(255,255,255,.18);
              padding: 5px 12px; border-radius: 999px; font-size: 0.82rem; }

/* ---------- 탭 ---------- */
.stTabs [role="tablist"] { gap: 6px; border-bottom: none !important; box-shadow: none !important; }
.stTabs [role="tab"] { background: #EFEDE6; border-radius: 12px 12px 0 0; padding: 11px 20px !important;
                       font-weight: 600; border: none !important; }
.stTabs [role="tab"] p { font-size: 0.95rem; font-weight: 600; }
.stTabs [role="tab"][aria-selected="true"] { background: #FFFFFF; }
.stTabs [role="tab"][aria-selected="true"] p { color: #3B5BDB; }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display: none; }
.stTabs [role="tabpanel"] { background: #FFFFFF; border-radius: 0 16px 16px 16px; padding: 24px 26px !important;
                            box-shadow: 0 1px 3px rgba(0,0,0,.05); }
header[data-testid="stHeader"] { background: transparent; }

/* ---------- 공통 카드 ---------- */
.stat { background: #F7F6F2; border-radius: 14px; padding: 16px 18px; border: 1px solid #ECE9E1; }
.stat .n { font-size: 1.75rem; white-space: nowrap; font-weight: 800; color: #1F2A37; line-height: 1.1; }
.stat .l { font-size: 0.85rem; color: #6B7280; margin-top: 2px; }
.section-title { font-size: 1.05rem; font-weight: 700; margin: 22px 0 10px; color: #1F2A37; display:flex; align-items:center; gap:8px; }
.section-title .count { background:#EFEDE6; color:#6B7280; font-size:.75rem; padding:2px 8px; border-radius:999px; }
.muted { color: #6B7280; font-size: 0.88rem; }

.paper { background: #FFFDF8; border: 1px solid #ECE6D6; border-radius: 12px; padding: 16px 18px;
         box-shadow: 0 2px 0 #F1ECDF; }
.paper .meta { font-size: 0.78rem; color: #8A8172; border-bottom: 1px dashed #E3DCCB; padding-bottom: 8px; margin-bottom: 10px; line-height: 1.6; }
.paper .body { font-size: 0.9rem; line-height: 1.7; color: #2B2B2B; }
.paper .id { font-weight: 800; color: #3B5BDB; margin-right: 6px; }

/* 업무 카드 */
.wcard { border: 1px solid #ECEAE4; border-left: 5px solid var(--c); border-radius: 12px;
         padding: 12px 16px; margin-bottom: 10px; background: #FFFFFF; }
.wcard .top { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.wcard .type { font-size: 0.72rem; font-weight: 700; color: var(--c); background: color-mix(in srgb, var(--c) 10%, white);
               padding: 2px 8px; border-radius: 999px; }
.wcard .title { font-weight: 700; font-size: 0.98rem; }
.wcard .detail { font-size: 0.9rem; color: #374151; margin-top: 6px; line-height: 1.6; }
.wcard .why { font-size: 0.86rem; color: #5F3DC4; background: #F3F0FF; border-radius: 8px; padding: 6px 10px; margin-top: 8px; }
.wcard .due { font-size: 0.75rem; font-weight: 700; color: #fff; background: #E8590C; padding: 2px 8px; border-radius: 6px; }
.wcard .change { font-size: 0.8rem; color: #8A5A00; background: #FFF4DB; border-radius: 6px; padding: 2px 8px; margin-top: 8px; display: inline-block; }
.evid { display: inline-block; font-size: 0.72rem; font-family: ui-monospace, Menlo, Consolas, monospace;
        background: #EDF2FF; color: #3B5BDB; padding: 1px 7px; border-radius: 6px; margin: 8px 4px 0 0; }
.evid.bad { background: #FFF0F0; color: #E03131; }
.overview { background: #F7F6F2; border-radius: 12px; padding: 14px 18px; line-height: 1.7; font-size: 0.95rem; }

/* 봇 */
[data-testid="stChatMessage"] { background: transparent; }
.ans { font-size: 0.97rem; line-height: 1.75; }
.ans-warn { background: #FFF4E6; border: 1px solid #FFD8A8; color: #8A4B00; border-radius: 12px; padding: 12px 16px; font-size: 0.93rem; }
.ev { border-radius: 10px; padding: 9px 12px; margin-top: 8px; font-size: 0.86rem; border: 1px solid; }
.ev.ok { background: #EBFBEE; border-color: #B2F2BB; }
.ev.warn { background: #FFF9DB; border-color: #FFE066; }
.ev .h { font-weight: 700; font-size: 0.78rem; margin-bottom: 3px; }
.ev.ok .h { color: #2B8A3E; } .ev.warn .h { color: #B26B00; }
.ev .q { color: #374151; }
.empty { text-align: center; padding: 36px 20px; color: #6B7280; }
.empty .big { font-size: 2.4rem; }
.empty .t { font-size: 1.1rem; font-weight: 700; color: #1F2A37; margin: 6px 0; }
.pending { background: #F8F9FA; border: 1px dashed #CED4DA; border-radius: 10px; padding: 8px 12px; margin-bottom: 6px; font-size: 0.9rem; }

/* 빈칸 질문 */
.gap { display: flex; gap: 14px; padding: 14px 4px; border-bottom: 1px solid #F1EFEA; }
.gap .num { flex: none; width: 30px; height: 30px; border-radius: 50%; background: #3B5BDB; color: #fff;
            font-weight: 700; display: flex; align-items: center; justify-content: center; font-size: 0.85rem; }
.gap .q { font-weight: 700; font-size: 0.98rem; }
.gap .r { color: #6B7280; font-size: 0.85rem; margin-top: 3px; }

.demo-note { background:#F3F0FF; color:#5F3DC4; border-radius:10px; padding:8px 12px; font-size:.84rem; margin:10px 0 4px; }
/* 버튼 */
.stButton button { border-radius: 10px; font-weight: 600; }
.stButton button[kind="secondary"] { background: #F7F6F2; border: 1px solid #E5E1D8; }
.stButton button[kind="secondary"]:hover { border-color: #3B5BDB; color: #3B5BDB; }
</style>
"""

e = escape


def hero(giver: str, taker: str, n: int, mock: bool, model: str) -> str:
    chips = []
    if giver or taker:
        chips.append(f"👤 {e(giver or '-')} → {e(taker or '-')}")
    chips.append(f"📚 자료 {n}개")
    chips.append("🧪 데모 모드 · API 미사용" if mock else f"⚡ {e(model)}")
    return (f'<div class="hero"><h1>전임자 AI</h1>'
            f'<p>담당자는 떠나도, 그 사람의 판단은 남긴다.</p>'
            f'<div class="chips">{"".join(f"<span class=chip>{c}</span>" for c in chips)}</div></div>')


def stat(n, label) -> str:
    return f'<div class="stat"><div class="n">{n}</div><div class="l">{e(label)}</div></div>'


def paper(p) -> str:
    meta = [f'<span class="id">{e(p.id)}</span>{e(p.date or "날짜 미상")}']
    if p.kind == "mail":
        meta.append(f"보낸사람 {e(p.sender)}")
        meta.append(f"받는사람 {e(p.recipients)}")
        meta.append(f"<b>{e(p.title)}</b>")
    elif p.kind == "chat":
        meta.append(f"💬 {e(p.title)} · {e(p.sender)}")
    else:
        meta.append(f"📄 <b>{e(p.title)}</b>")
    return f'<div class="paper"><div class="meta">{"<br>".join(meta)}</div><div class="body">{e(p.text).replace(chr(10), "<br>")}</div></div>'


def work_card(c: dict) -> str:
    color = TYPE_COLOR.get(c["type"], "#495057")
    top = [f'<span class="type">{TYPE_ICON.get(c["type"], "")} {e(c["type"])}</span>',
           f'<span class="title">{e(c["title"])}</span>']
    if c.get("due"):
        top.append(f'<span class="due">기한 {e(c["due"])}</span>')
    body = [f'<div class="detail">{e(c["detail"])}</div>']
    if c.get("why"):
        body.append(f'<div class="why">💡 이유 — {e(c["why"])}</div>')
    if c.get("change_note"):
        body.append(f'<div class="change">🔁 {e(c["change_note"])}</div>')
    ev = "".join(f'<span class="evid">{e(i)}</span>' for i in c.get("evidence_ids", []))
    if not c.get("evidence_ids"):
        ev = '<span class="evid bad">⚠ 근거 없음</span>'
    return (f'<div class="wcard" style="--c:{color}"><div class="top">{"".join(top)}</div>'
            f'{"".join(body)}<div>{ev}</div></div>')


def evidence(ev: dict) -> str:
    ok = ev["status"] == "verified"
    head = {"verified": "✅ 근거 확인됨", "wrong_id": "⚠️ 인용문은 있으나 ID가 다름",
            "not_found": "⚠️ 원문에서 찾을 수 없음"}[ev["status"]]
    where = e(ev["id"]) + (f" → 실제 {e(ev['actual_id'])}" if ev.get("actual_id") else "")
    return (f'<div class="ev {"ok" if ok else "warn"}"><div class="h">{head} · {where}</div>'
            f'<div class="q">“{e(ev["quote"])}”</div></div>')


def empty(icon: str, title: str, desc: str) -> str:
    return f'<div class="empty"><div class="big">{icon}</div><div class="t">{e(title)}</div><div>{e(desc)}</div></div>'


def gap(i: int, g: dict) -> str:
    rel = " ".join(f'<span class="evid">{e(x)}</span>' for x in g.get("related_ids", []))
    return (f'<div class="gap"><div class="num">{i}</div><div><div class="q">{e(g["question"])}</div>'
            f'<div class="r">{e(g["reason"])}</div><div>{rel}</div></div></div>')
