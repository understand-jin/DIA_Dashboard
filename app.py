import streamlit as st
import pandas as pd
from datetime import datetime
from pathlib import Path
import io

from utils import (
    preprocess_df,
    extract_table_any_excel,
    load_csv_any_encoding,
    parse_html_tables,
    read_excel_with_smart_header,
    normalize_mat_code
)
from daynight_theme import inject_theme, page_header, sidebar_branding, sidebar_nav_section, section_header, kpi_card

st.set_page_config(page_title="Daily Inventory Action Dashboard", layout="wide", page_icon="📊")

# ── DayNight Admin 테마 주입 ──
inject_theme()

# ── [헬퍼 함수] 파일 로딩 로직 (Data_Upload.py에서 이식) ──
@st.cache_data(show_spinner=False)
def load_file_bytes(file_bytes: bytes, filename: str):
    lower = filename.lower()
    result = {}
    if lower.endswith(".csv"):
        df = load_csv_any_encoding(file_bytes)
        result[filename] = df
        return result
    if lower.endswith((".xlsx", ".xls")):
        try:
            xls = pd.ExcelFile(io.BytesIO(file_bytes))
            for sheet_name in xls.sheet_names:
                df = read_excel_with_smart_header(file_bytes, sheet_name=sheet_name, scan_rows=80)
                base = filename.replace(".xlsx", "").replace(".xls", "")
                new_name = f"{base}_{sheet_name}.xlsx"
                result[new_name] = df
            return result
        except Exception:
            df = parse_html_tables(file_bytes)
            result[filename] = df
            return result
    return result

# ── 디자인 시스템 확장 (스크린샷 스타일 반영) ──
st.markdown("""
<style>
    /* 전체 레이아웃 너비 확장 */
    .block-container {
        padding-top: 0rem !important;
        padding-left: 0rem !important;
        padding-right: 0rem !important;
        max-width: 97% !important;
    }
    
    /* 상단 블루 배너 */
    .hero-banner {
        background: linear-gradient(90deg, #1E3A8A 0%, #2563EB 100%);
        padding: 2.5rem 3rem;
        color: white;
        margin-bottom: 2rem;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
    }
    .hero-banner h1 {
        margin: 0;
        font-size: 2.2rem;
        font-weight: 800;
        letter-spacing: -0.02em;
        color: white !important;
    }
    .hero-banner p {
        margin: 8px 0 0 0;
        font-size: 0.95rem;
        opacity: 0.9;
        font-weight: 500;
        color: #DBEAFE !important;
    }

    /* 검색창 컨테이너 */
    .search-container {
        margin: -1.5rem 3rem 2rem 3rem;
        background: white;
        padding: 0.5rem 1.5rem;
        border-radius: 12px;
        box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.1);
        border: 1px solid #E2E8F0;
    }

    /* 본문 콘텐츠 여백 */
    .content-area {
        padding: 0 3rem 3rem 3rem;
    }

    /* 커스텀 HTML 표 디자인 (Minimalist Crystal) */
    .custom-table-container {
        width: 100%;
        overflow-x: auto;
        margin-top: 10px;
        border-radius: 12px;
        border: 1px solid #f1f5f9;
        background: #ffffff;
    }
    .custom-report-table {
        width: 100%;
        border-collapse: collapse;
        font-family: 'Inter', sans-serif;
        font-size: 11px;
    }
    .custom-report-table th {
        background-color: #f8fafc;
        color: #64748b;
        font-weight: 600;
        text-align: left;
        padding: 10px;
        border-bottom: 1px solid #e2e8f0;
        white-space: nowrap;
    }
    .custom-report-table td {
        padding: 8px 10px;
        border-bottom: 1px solid #f8fafc;
        color: #334155;
        height: 32px;
        white-space: nowrap;
    }
    .custom-report-table tr:hover {
        background-color: #f1f5f9;
    }

    /* KPI 배지 스타일 */
    .status-badge-custom {
        display: inline-block;
        border-radius: 20px;
        padding: 2px 14px;
        font-size: 0.75rem;
        font-weight: 700;
        margin-left: 10px;
    }

    /* 프리미엄 기능 카드 스타일 */
    .feature-card {
        background: white;
        border-radius: 16px;
        padding: 1.8rem;
        height: 100%;
        min-height: 240px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        border: 1px solid #E2E8F0;
        position: relative;
        overflow: hidden;
    }
    .feature-card:hover {
        transform: translateY(-8px);
        box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
        border-color: #3B82F6;
    }
    .feature-card::after {
        content: '';
        position: absolute;
        top: 0; left: 0; width: 100%; height: 4px;
        background: transparent;
        transition: background 0.3s;
    }
    .feature-card.blue:hover::after { background: #3B82F6; }
    .feature-card.green:hover::after { background: #10B981; }
    .feature-card.orange:hover::after { background: #F59E0B; }
    
    .feature-icon {
        font-size: 2.5rem;
        margin-bottom: 0.8rem;
    }
    .feature-title {
        font-size: 1.15rem;
        font-weight: 800;
        margin-bottom: 0.5rem;
        color: #1E293B;
    }
    .feature-desc {
        font-size: 0.88rem;
        color: #64748B;
        line-height: 1.6;
    }
    .feature-btn {
        display: block;
        width: 100%;
        padding: 0.7rem;
        text-align: center;
        border-radius: 10px;
        font-weight: 700;
        font-size: 0.9rem;
        text-decoration: none !important;
        margin-top: 1.2rem;
        transition: opacity 0.2s;
    }
    .feature-btn:hover { opacity: 0.9; color: white !important; }
</style>
""", unsafe_allow_html=True)

# ── 사이드바 브랜딩 ──
sidebar_branding("Daily Inventory Action", "v2.0")
sidebar_nav_section("Navigation")
st.sidebar.info("왼쪽 메뉴에서 원하는 기능을 선택하세요.")

# ── [1] 상단 블루 배너 (제목만 노출) ──
st.markdown(f"""
<div class="hero-banner" style="text-align: center;">
    <h1>Daily Inventory Action Dashboard</h1>
</div>
""", unsafe_allow_html=True)

# ── [2] 전역 검색창 ──
with st.container():
    st.markdown('<div class="search-container">', unsafe_allow_html=True)
    search_query = st.text_input("🔍 품목코드 또는 품목명 검색...", label_visibility="collapsed")
    st.markdown('</div>', unsafe_allow_html=True)

st.markdown('<div class="content-area">', unsafe_allow_html=True)

# ── [3] 공급리스크 섹션 헤더 (클릭 시 상세 페이지 이동) ──
st.markdown("""
<a href="/Supply_Risk" target="_self" style="text-decoration:none; color:inherit;">
    <div style="display:flex; align-items:center; margin-bottom:1.5rem; cursor:pointer;">
        <h2 style="margin:0; font-size:1.5rem; font-weight:800; color:#1E293B;">- 공급리스크</h2>
        <span class="status-badge-custom" style="background:#2563EB; color:white;">Supply Risk</span>
        <span style="margin-left:auto; color:#94A3B8; font-size:0.9rem; font-weight:600;">상세보기 ➔</span>
    </div>
</a>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════
# 💡 주요 기능 카드
# ══════════════════════════════════════════════
section_header("⚡ 주요 기능", "원하는 기능을 선택하여 시작하세요")

col1, col2, col3 = st.columns(3, gap="large")

with col1:
    st.markdown("""
        <div class="feature-card blue">
            <div>
                <div class="feature-icon">📥</div>
                <div class="feature-title">Data Upload</div>
                <div class="feature-desc">분기별/월별/일별 데이터를 업로드하고 전처리하여 표준화합니다.</div>
            </div>
            <a href="/Data_Upload" target="_self" class="feature-btn" style="background:#3B82F6; color:white;">📥 Data Upload 바로가기</a>
        </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
        <div class="feature-card green">
            <div>
                <div class="feature-icon">📋</div>
                <div class="feature-title">Table Manager</div>
                <div class="feature-desc">마스터 데이터 관리 및 전체 재고 현황을 상세 조회하고 관리합니다.</div>
            </div>
            <a href="/Table_Manager" target="_self" class="feature-btn" style="background:#10B981; color:white;">📋 Table Manager 바로가기</a>
        </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
        <div class="feature-card orange">
            <div>
                <div class="feature-icon">⚠️</div>
                <div class="feature-title">Supply Risk</div>
                <div class="feature-desc">재고일수 기반의 수급 리스크를 시각화하고 긴급 품목을 모니터링합니다.</div>
            </div>
            <a href="/Supply_Risk" target="_self" class="feature-btn" style="background:#F59E0B; color:white;">⚠️ Supply Risk 바로가기</a>
        </div>
    """, unsafe_allow_html=True)

st.divider()

# ══════════════════════════════════════════════
# 📅 실시간 데이터 조회 조건
# ══════════════════════════════════════════════
section_header("📅 실시간 데이터 조회", "조회 날짜와 시간대를 선택하면 공급리스크 현황을 확인합니다")

with st.container(border=True):
    c1, c2, c3 = st.columns([2, 1, 3])
    with c1:
        sel_date = st.date_input("📅 조회 일자", datetime.now(), key="global_date")
    with c2:
        current_hour = datetime.now().hour
        period_idx = 0 if current_hour < 12 else 1
        sel_period = st.selectbox("🕐 시간대", ["오전", "오후"], index=period_idx, key="global_period")
    with c3:
        uploaded_file = st.file_uploader("📥 품절현황조회 퀵 업로드 & 분석", type=["xlsx", "xls", "csv"], key="dash_uploader")
        if uploaded_file:
            if st.button("🚀 즉시 분석 및 갱신", use_container_width=True):
                try:
                    with st.spinner("📊 데이터를 분석하고 전처리 중입니다..."):
                        loaded = load_file_bytes(uploaded_file.getvalue(), uploaded_file.name)
                        if loaded:
                            df_key = list(loaded.keys())[0]
                            raw_df = loaded[df_key]
                            # 전처리 로직
                            wanted_cols = ["자재", "자재명", "자재 유형", "플랜트", "재고일수", "당월출하", "3개월 평균출하", "전전월출하", "전월출하", "주문가능량(이동포함)"]
                            shortage_df = raw_df[[c for c in wanted_cols if c in raw_df.columns]].copy()
                            # 마스트 매핑
                            year_n, month_s = str(sel_date.year), f"{sel_date.month}월"
                            m_path = Path("Datas") / "MonthData" / year_n / month_s / "적정재고기준.csv"
                            if m_path.exists():
                                m_df = pd.read_csv(m_path, encoding="utf-8-sig", dtype=str)
                                m_df["_key"] = normalize_mat_code(m_df["자재"])
                                shortage_df["_key"] = normalize_mat_code(shortage_df["자재"])
                                merged = shortage_df.merge(m_df[["_key", "내역", "사업부", "min", "max"]].drop_duplicates("_key"), on="_key", how="inner").drop(columns=["_key"])
                                for c in ["재고일수", "min", "max"]:
                                    if c in merged.columns: merged[c] = pd.to_numeric(merged[c], errors="coerce")
                                def classify(r):
                                    d, mn, mx = r.get("재고일수"), r.get("min"), r.get("max")
                                    if pd.isna(d): return ""
                                    if not pd.isna(mn) and d < mn: return "부족"
                                    if not pd.isna(mx) and d > mx: return "과잉"
                                    return "적정"
                                merged["상태"] = merged.apply(classify, axis=1)
                                s_dir = Path("Datas") / "DailyData" / f"{sel_date.year}년" / month_s / f"{sel_date.day}일" / sel_period
                                s_dir.mkdir(parents=True, exist_ok=True)
                                merged.to_csv(s_dir / "DayOfInventory.csv", index=False, encoding="utf-8-sig")
                                st.success("✅ 분석 완료! 데이터가 갱신되었습니다.")
                                st.rerun()
                except Exception as e:
                    st.error(f"❌ 분석 중 오류: {e}")

target_year = f"{sel_date.year}년"
target_month = f"{sel_date.month}월"
target_day = f"{sel_date.day}일"

doi_path = (
    Path("Datas")
    / "DailyData"
    / target_year
    / target_month
    / target_day
    / sel_period
    / "DayOfInventory.csv"
)

# ── [4] 재고 리스크 상세 테이블 표시 로직 ──
if doi_path.exists():
    try:
        df = pd.read_csv(doi_path, encoding="utf-8-sig")
        df["재고일수"] = pd.to_numeric(df["재고일수"], errors="coerce").fillna(0).astype(int)
        
        # 검색 필터 적용
        if search_query:
            q = search_query.strip().lower()
            df = df[
                df["자재"].astype(str).str.contains(q, case=False) |
                df["자재명"].astype(str).str.contains(q, case=False)
            ]

        # ── 리스크 테이블 렌더링 함수 ──
        def render_compact_table(base_df, title, badge_text, badge_bg="#FEF2F2", badge_color="#DC2626"):
            with st.container(border=True):
                st.markdown(f"""
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:1rem;">
                    <span style="font-size:1.1rem; font-weight:700; color:#1E293B;">{title}</span>
                    <span style="background:{badge_bg}; color:{badge_color}; border-radius:6px; padding:2px 10px; font-size:0.75rem; font-weight:700;">{badge_text}</span>
                </div>
                """, unsafe_allow_html=True)
                
                if base_df.empty:
                    st.info("해당하는 데이터가 없습니다.")
                    return

                # 중앙 요약 숫자
                st.markdown(f"""
                <div style="text-align:center; padding:1.5rem 0;">
                    <h1 style="color:#DC2626; font-size:3.5rem; margin:0;">{len(base_df):,}개</h1>
                    <p style="color:#64748B; font-weight:600; font-size:0.9rem;">{title} 품목</p>
                </div>
                """, unsafe_allow_html=True)

                # 스타일링 및 컬럼 정리
                table_df = base_df.copy().sort_values("재고일수", ascending=True)
                disp_map = {"자재 유형": "유형", "3개월 평균출하": "3개월평균", "주문가능량(이동포함)": "주문가능"}
                table_df = table_df.rename(columns=disp_map)
                cols = ["상태", "자재", "자재명", "재고일수", "주문가능", "3개월평균", "전월출하", "당월출하"]
                table_df = table_df[[c for c in cols if c in table_df.columns]].fillna("")

                # 스타일러
                styled = table_df.style.map(lambda v: "background-color: #FFCDD2;" if v == "부족" else
                                          ("background-color: #C8E6C9;" if v == "적정" else
                                           ("background-color: #BBDEFB;" if v == "과잉" else "")), subset=["상태"])
                
                if "재고일수" in table_df.columns:
                    styled = styled.map(lambda v: "color: red; font-weight: bold;", subset=["재고일수"])
                
                # HTML 렌더링
                html = styled.hide(axis="index").to_html()
                html = html.replace('<table', '<table class="custom-report-table"')
                st.markdown(f'<div class="custom-table-container">{html}</div>', unsafe_allow_html=True)

        # 2열 배치
        col_30, col_60 = st.columns(2, gap="medium")
        
        with col_30:
            df_30 = df[df["재고일수"] < 30]
            render_compact_table(df_30, "재고회전일 30일 미만", "긴급")

        with col_60:
            df_60 = df[(df["재고일수"] >= 30) & (df["재고일수"] < 60)]
            render_compact_table(df_60, "재고회전일 30일~60일 미만", "주의", badge_bg="#FFFBEB", badge_color="#D97706")

        st.markdown('</div>', unsafe_allow_html=True) # content-area close
    except Exception as e:
        st.error(f"❌ 데이터 로드 중 오류 발생: {e}")
else:
    st.info(f"📂 {target_year} {target_month} {target_day} {sel_period}에 대한 리스크 데이터가 준비되지 않았습니다.\n\n**Data Upload** 페이지에서 품절현황조회 파일을 먼저 업로드해 주세요.")

st.divider()

# ── 푸터 ──
st.markdown("""
<div style="
    text-align: center;
    color: #94A3B8;
    font-size: 0.82rem;
    padding: 1.5rem 0 0.5rem 0;
    font-weight: 500;
">
    © 2026 <b style="color:#64748B;">DIA Dashboard System</b> &nbsp;·&nbsp; Designed for Operation Team &nbsp;·&nbsp; Data-Driven Intelligence
</div>
""", unsafe_allow_html=True)
