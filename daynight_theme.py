"""
DayNight Admin 디자인 테마 모듈
templatemo.com/tm-608-daynight-admin 디자인 기반
"""
import streamlit as st


# ──────────────────────────────────────────────────────────
# 색상 팔레트 (DayNight Admin 기반)
# ──────────────────────────────────────────────────────────
COLORS = {
    "bg":          "#F0F2F5",
    "card_bg":     "#FFFFFF",
    "primary":     "#4A90D9",
    "primary_dark":"#2563EB",
    "text":        "#1E293B",
    "text_sub":    "#64748B",
    "danger":      "#EF4444",
    "success":     "#22C55E",
    "warning":     "#F59E0B",
    "info":        "#3B82F6",
    "border":      "#E2E8F0",
    "sidebar_bg":  "#1E293B",
    "sidebar_text":"#CBD5E1",
    "sidebar_active": "#4A90D9",
}


def get_css() -> str:
    """DayNight Admin 스타일의 전체 CSS 반환"""
    return f"""
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">

<style>
/* ── 전역 폰트 및 배경 ── */
html, body, [class*="css"] {{
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
}}

.stApp {{
    background-color: {COLORS['bg']} !important;
}}

/* ── 사이드바 ── */
section[data-testid="stSidebar"] {{
    background-color: {COLORS['sidebar_bg']} !important;
    border-right: none !important;
    box-shadow: 4px 0 12px rgba(0,0,0,0.15) !important;
}}

section[data-testid="stSidebar"] * {{
    color: {COLORS['sidebar_text']} !important;
}}

section[data-testid="stSidebar"] .stMarkdown h1,
section[data-testid="stSidebar"] .stMarkdown h2,
section[data-testid="stSidebar"] .stMarkdown h3 {{
    color: #FFFFFF !important;
    font-weight: 700 !important;
}}

/* 사이드바 네비게이션 링크 */
section[data-testid="stSidebar"] a {{
    color: {COLORS['sidebar_text']} !important;
    font-weight: 500 !important;
    border-radius: 8px;
    padding: 4px 8px;
    transition: all 0.2s;
}}

section[data-testid="stSidebar"] a:hover {{
    color: #FFFFFF !important;
    background-color: rgba(74, 144, 217, 0.2) !important;
}}

/* ── 메인 콘텐츠 패딩 ── */
.block-container {{
    padding: 2rem 2.5rem 2rem 2.5rem !important;
    max-width: 1400px !important;
}}

/* ── 카드 스타일 (st.container border=True) ── */
div[data-testid="stVerticalBlock"] > div[data-testid="stVerticalBlockBorderWrapper"] {{
    background-color: {COLORS['card_bg']} !important;
    border: 1px solid {COLORS['border']} !important;
    border-radius: 12px !important;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06) !important;
    transition: box-shadow 0.2s ease, transform 0.2s ease !important;
    padding: 0.5rem !important;
}}

div[data-testid="stVerticalBlock"] > div[data-testid="stVerticalBlockBorderWrapper"]:hover {{
    box-shadow: 0 6px 24px rgba(0, 0, 0, 0.1) !important;
}}

/* ── 메트릭 카드 ── */
div[data-testid="stMetric"] {{
    background-color: {COLORS['card_bg']} !important;
    border: 1px solid {COLORS['border']} !important;
    border-radius: 12px !important;
    padding: 1rem 1.25rem !important;
    box-shadow: 0 2px 8px rgba(0,0,0,0.05) !important;
    transition: box-shadow 0.2s ease !important;
}}

div[data-testid="stMetric"]:hover {{
    box-shadow: 0 4px 16px rgba(74, 144, 217, 0.15) !important;
}}

div[data-testid="stMetricLabel"] {{
    font-size: 0.8rem !important;
    font-weight: 600 !important;
    color: {COLORS['text_sub']} !important;
    text-transform: uppercase !important;
    letter-spacing: 0.05em !important;
}}

div[data-testid="stMetricValue"] {{
    font-size: 1.8rem !important;
    font-weight: 700 !important;
    color: {COLORS['text']} !important;
}}

div[data-testid="stMetricDelta"] {{
    font-size: 0.8rem !important;
    font-weight: 600 !important;
}}

/* ── 탭 ── */
div[data-testid="stTabs"] button[data-baseweb="tab"] {{
    font-weight: 600 !important;
    font-size: 0.9rem !important;
    color: {COLORS['text_sub']} !important;
    border-radius: 8px 8px 0 0 !important;
    padding: 0.6rem 1.2rem !important;
    transition: all 0.2s !important;
}}

div[data-testid="stTabs"] button[aria-selected="true"] {{
    color: {COLORS['primary']} !important;
    border-bottom-color: {COLORS['primary']} !important;
    background-color: rgba(74, 144, 217, 0.06) !important;
}}

/* ── 버튼 ── */
div[data-testid="stButton"] > button {{
    background: linear-gradient(135deg, {COLORS['primary']}, {COLORS['primary_dark']}) !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    font-size: 0.875rem !important;
    padding: 0.5rem 1.25rem !important;
    transition: all 0.2s ease !important;
    box-shadow: 0 2px 8px rgba(74, 144, 217, 0.3) !important;
}}

div[data-testid="stButton"] > button:hover {{
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 16px rgba(74, 144, 217, 0.4) !important;
}}

div[data-testid="stButton"] > button:active {{
    transform: translateY(0px) !important;
}}

/* ── 다운로드 버튼 ── */
div[data-testid="stDownloadButton"] > button {{
    background: linear-gradient(135deg, #22C55E, #16A34A) !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    padding: 0.5rem 1.25rem !important;
    transition: all 0.2s ease !important;
    box-shadow: 0 2px 8px rgba(34, 197, 94, 0.3) !important;
}}

div[data-testid="stDownloadButton"] > button:hover {{
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 16px rgba(34, 197, 94, 0.4) !important;
}}

/* ── 인풋, 셀렉트박스 ── */
div[data-baseweb="input"] > div,
div[data-baseweb="select"] > div {{
    border-radius: 8px !important;
    border-color: {COLORS['border']} !important;
    background-color: #FAFBFC !important;
    transition: border-color 0.2s, box-shadow 0.2s !important;
}}

div[data-baseweb="input"]:focus-within > div,
div[data-baseweb="select"]:focus-within > div {{
    border-color: {COLORS['primary']} !important;
    box-shadow: 0 0 0 3px rgba(74, 144, 217, 0.15) !important;
}}

/* ── 알림 박스 ── */
div[data-testid="stAlert"] {{
    border-radius: 10px !important;
    border-left-width: 4px !important;
    font-weight: 500 !important;
}}

/* ── 데이터프레임 ── */
div[data-testid="stDataFrame"] {{
    border-radius: 10px !important;
    overflow: hidden !important;
    border: 1px solid {COLORS['border']} !important;
    box-shadow: 0 1px 6px rgba(0,0,0,0.05) !important;
}}

/* ── 구분선 ── */
hr {{
    border: none !important;
    height: 1px !important;
    background: linear-gradient(to right, transparent, {COLORS['border']}, transparent) !important;
    margin: 1.5rem 0 !important;
}}

/* ── 라디오 버튼 ── */
div[data-testid="stRadio"] > div {{
    background: {COLORS['bg']} !important;
    border-radius: 8px !important;
    padding: 2px 4px !important;
    display: inline-flex !important;
    gap: 4px !important;
}}

/* ── 스피너 ── */
div[data-testid="stSpinner"] {{
    color: {COLORS['primary']} !important;
}}

/* ── 파일 업로더 ── */
div[data-testid="stFileUploader"] {{
    border: 2px dashed {COLORS['border']} !important;
    border-radius: 12px !important;
    background-color: #FAFBFC !important;
    transition: border-color 0.2s !important;
    padding: 1rem !important;
}}

div[data-testid="stFileUploader"]:hover {{
    border-color: {COLORS['primary']} !important;
    background-color: rgba(74, 144, 217, 0.03) !important;
}}

/* ── 익스팬더 ── */
div[data-testid="stExpander"] {{
    border: 1px solid {COLORS['border']} !important;
    border-radius: 10px !important;
    background-color: {COLORS['card_bg']} !important;
    overflow: hidden !important;
}}

div[data-testid="stExpander"] summary {{
    font-weight: 600 !important;
    color: {COLORS['text']} !important;
    padding: 0.75rem 1rem !important;
    background-color: #FAFBFC !important;
}}

div[data-testid="stExpander"] summary:hover {{
    background-color: rgba(74, 144, 217, 0.05) !important;
}}

/* ── 페이지 링크 (사이드바에서 페이지 이동) ── */
div[data-testid="stPageLink"] a {{
    border-radius: 8px !important;
    font-weight: 600 !important;
    transition: all 0.2s !important;
}}

/* ── 툴팁 ── */
div[data-testid="stTooltipHoverTarget"] {{
    color: {COLORS['primary']} !important;
}}
</style>
"""


def inject_theme():
    """페이지에 DayNight 테마 CSS를 주입"""
    st.markdown(get_css(), unsafe_allow_html=True)


def page_header(title: str, subtitle: str = "", icon: str = ""):
    """DayNight Admin 스타일의 페이지 헤더 렌더링"""
    icon_html = '<span style="font-size:2rem;margin-right:0.5rem;">' + icon + '</span>' if icon else ""
    sub_html = ('<p style="margin:0;color:' + COLORS['text_sub'] + ';font-size:1rem;font-weight:400;">' + subtitle + '</p>') if subtitle else ""
    mb = "0.4rem" if subtitle else "0"
    html = (
        '<div style="background:linear-gradient(135deg,' + COLORS['card_bg'] + ' 0%,#F8FAFF 100%);'
        'border:1px solid ' + COLORS['border'] + ';border-radius:14px;padding:1.5rem 2rem;'
        'margin-bottom:1.5rem;box-shadow:0 2px 12px rgba(74,144,217,0.08);">'
        '<div style="display:flex;align-items:center;margin-bottom:' + mb + ';">' + icon_html +
        '<h1 style="margin:0;font-size:1.75rem;font-weight:800;color:' + COLORS['text'] + ';line-height:1.2;">'
        + title + '</h1></div>' + sub_html + '</div>'
    )
    st.markdown(html, unsafe_allow_html=True)


def section_header(title: str, subtitle: str = ""):
    """섹션 헤더 (DayNight 카드 스타일)"""
    sub_html = ('<p style="margin:4px 0 0;color:' + COLORS['text_sub'] + ';font-size:0.85rem;">' + subtitle + '</p>') if subtitle else ""
    bar = ('<span style="display:inline-block;width:4px;height:1.2em;'
           'background:linear-gradient(180deg,' + COLORS['primary'] + ',' + COLORS['primary_dark'] + ');'
           'border-radius:2px;margin-right:0.4rem;"></span>')
    html = (
        '<div style="margin:1.5rem 0 1rem 0;">'
        '<h3 style="margin:0;font-size:1.1rem;font-weight:700;color:' + COLORS['text'] + ';'
        'display:flex;align-items:center;gap:0.5rem;">'
        + bar + title + '</h3>' + sub_html + '</div>'
    )
    st.markdown(html, unsafe_allow_html=True)


def kpi_card(col, label: str, value: str, delta: str = "", delta_positive: bool = True, icon: str = "", color: str = None):
    """DayNight 스타일 KPI 카드 렌더링 (st.column 내부에서 사용)"""
    if color is None:
        color = COLORS['primary']
    delta_color = COLORS['success'] if delta_positive else COLORS['danger']
    delta_icon = "↑" if delta_positive else "↓"
    delta_html = f"""
    <p style="margin:0; font-size:0.78rem; font-weight:600; color:{delta_color};">
        {delta_icon} {delta}
    </p>
    """ if delta else ""
    icon_html = f"""
    <div style="
        position: absolute;
        right: 1.25rem;
        top: 50%;
        transform: translateY(-50%);
        width: 42px;
        height: 42px;
        background: linear-gradient(135deg, {color}22, {color}44);
        border-radius: 10px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.2rem;
    ">{icon}</div>
    """ if icon else ""
    with col:
        st.markdown(f"""
        <div style="
            background: {COLORS['card_bg']};
            border: 1px solid {COLORS['border']};
            border-left: 4px solid {color};
            border-radius: 12px;
            padding: 1.2rem 1.25rem;
            position: relative;
            box-shadow: 0 2px 8px rgba(0,0,0,0.05);
            transition: all 0.2s;
            min-height: 100px;
        ">
            {icon_html}
            <p style="margin:0 0 0.3rem 0; font-size:0.78rem; font-weight:600; color:{COLORS['text_sub']}; text-transform:uppercase; letter-spacing:0.05em;">{label}</p>
            <p style="margin:0 0 0.3rem 0; font-size:1.65rem; font-weight:800; color:{COLORS['text']}; line-height:1.1;">{value}</p>
            {delta_html}
        </div>
        """, unsafe_allow_html=True)


def status_badge(text: str, status: str) -> str:
    """상태 배지 HTML 반환 (status: 'danger'|'success'|'warning'|'info')"""
    colors = {
        "danger":  (COLORS['danger'],  "#FEF2F2"),
        "success": (COLORS['success'], "#F0FDF4"),
        "warning": (COLORS['warning'], "#FFFBEB"),
        "info":    (COLORS['info'],    "#EFF6FF"),
    }
    text_color, bg_color = colors.get(status, (COLORS['text_sub'], COLORS['bg']))
    return f"""<span style="
        display: inline-block;
        background: {bg_color};
        color: {text_color};
        border: 1px solid {text_color}33;
        border-radius: 6px;
        padding: 2px 10px;
        font-size: 0.78rem;
        font-weight: 700;
    ">{text}</span>"""


def sidebar_branding(app_name: str = "DIA Dashboard", version: str = "v2.0"):
    """사이드바 브랜딩 영역"""
    st.sidebar.markdown(f"""
    <div style="
        padding: 1.5rem 0.5rem 1rem 0.5rem;
        border-bottom: 1px solid rgba(255,255,255,0.1);
        margin-bottom: 1rem;
    ">
        <div style="
            display: flex;
            align-items: center;
            gap: 0.6rem;
            margin-bottom: 0.3rem;
        ">
            <div style="
                width: 32px;
                height: 32px;
                background: linear-gradient(135deg, {COLORS['primary']}, {COLORS['primary_dark']});
                border-radius: 8px;
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 1rem;
                flex-shrink: 0;
            ">📊</div>
            <span style="
                font-size: 1.1rem;
                font-weight: 800;
                color: #FFFFFF;
                letter-spacing: -0.02em;
            ">{app_name}</span>
        </div>
        <p style="
            margin: 0;
            font-size: 0.72rem;
            color: rgba(203, 213, 225, 0.6);
            padding-left: 40px;
        ">{version} · Operation System</p>
    </div>
    """, unsafe_allow_html=True)


def sidebar_nav_section(label: str):
    """사이드바 네비게이션 섹션 라벨"""
    st.sidebar.markdown(f"""
    <p style="
        margin: 1.2rem 0 0.4rem 0.5rem;
        font-size: 0.7rem;
        font-weight: 700;
        color: rgba(203, 213, 225, 0.5);
        text-transform: uppercase;
        letter-spacing: 0.1em;
    ">{label}</p>
    """, unsafe_allow_html=True)
