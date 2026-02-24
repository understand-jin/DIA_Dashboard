import streamlit as st
import pandas as pd
from datetime import datetime
from pathlib import Path

st.set_page_config(page_title="DIA Dashboard - Operation System", layout="wide")

# -----------------------------
# 🎨 커스텀 CSS (Aesthetics)
# -----------------------------
st.markdown("""
    <style>
    /* 메인 타이틀 그라데이션 및 디자인 */
    .main-title {
        font-size: 4rem !important;
        font-weight: 800 !important;
        background: linear-gradient(90deg, #1E3A8A, #3B82F6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem !important;
        text-align: center;
    }
    .sub-title {
        font-size: 1.2rem !important;
        color: #64748b !important;
        text-align: center;
        margin-bottom: 2rem !important;
    }
    
    /* 섹션 헤더 스타일 */
    .section-header {
        font-size: 1.8rem !important;
        font-weight: 700 !important;
        color: #1e293b !important;
        margin-top: 2rem !important;
        margin-bottom: 1rem !important;
        padding-left: 0.5rem;
        border-left: 5px solid #3b82f6;
    }

    /* 카드 컨테이너 스타일 보정 */
    div[data-testid="stVerticalBlock"] > div[style*="border: 1px solid"] {
        border-radius: 15px !important;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06) !important;
        transition: transform 0.2s ease-in-out, box-shadow 0.2s ease-in-out !important;
    }
    
    /* 리스크 레이블 스타일 */
    .risk-label {
        font-size: 1.1rem !important;
        font-weight: 600 !important;
        color: #334155 !important;
        margin-bottom: 10px !important;
    }
    
    /* 구분선 스타일 */
    hr {
        margin: 2rem 0 !important;
        border: 0;
        height: 1px;
        background-image: linear-gradient(to right, rgba(0,0,0,0), rgba(0,0,0,0.1), rgba(0,0,0,0));
    }
    </style>
""", unsafe_allow_html=True)

# 사이드바 레이아웃
st.sidebar.markdown("# 🚀 메뉴")
st.sidebar.info("왼쪽 메뉴 또는 아래 카드에서 원하는 기능을 선택하세요.")

# -----------------------------
# 🏢 히어로 섹션
# -----------------------------
st.markdown('<h1 class="main-title">⚙️ DIA Dashboard</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-title">데이터 기반의 효율적인 관리 및 수급 리스크 분석을 위한 자동화 시스템</p>', unsafe_allow_html=True)

st.divider()

# -----------------------------
# 💡 1단계: 주요 기능 안내
# -----------------------------
st.markdown('<p class="section-header">💡 주요 기능 안내</p>', unsafe_allow_html=True)

col1, col2, col3 = st.columns(3)
with col1:
    with st.container(border=True):
        st.markdown("### 📥 Data Upload")
        st.write("분기별/월별/일별 데이터를 업로드하고 표준화합니다.")
        st.page_link("pages/1_Data_Upload.py", label="Data Upload로 이동", icon="📥", use_container_width=True)
with col2:
    with st.container(border=True):
        st.markdown("### 📋 Table Manager")
        st.write("마스터 데이터 관리 및 상세 재고 내역을 조회합니다.")
        st.page_link("pages/2_Table_Manager.py", label="Table Manager로 이동", icon="📋", use_container_width=True)
with col3:
    with st.container(border=True):
        st.markdown("### ⚠️ Supply Risk")
        st.write("재고일수 기반의 수급 리스크를 시각화하고 모니터링합니다.")
        st.page_link("pages/3_Supply_Risk.py", label="Supply Risk로 이동", icon="⚠️", use_container_width=True)

st.divider()

# -----------------------------
# 📅 2단계: 데이터 조회 조건 선택
# -----------------------------
st.markdown('<p class="section-header">📅 실시간 데이터 조회</p>', unsafe_allow_html=True)

with st.container(border=True):
    c1, c2, c3 = st.columns([2, 1, 3])
    with c1:
        sel_date = st.date_input("📅 조회 일자", datetime.now())
    with c2:
        current_hour = datetime.now().hour
        period_idx = 0 if current_hour < 12 else 1
        sel_period = st.selectbox("🕐 시간대", ["오전", "오후"], index=period_idx)
    with c3:
        st.info(f"📍 현재 경로: **{sel_date.year}년 {sel_date.month}월 {sel_date.day}일 {sel_period}** 데이터를 기반으로 분석합니다.")

# 데이터 로딩용 변수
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

# -----------------------------
# 📊 3단계: <공급리스크> 통합 요약
# -----------------------------
st.markdown('<p class="section-header">📊 공급리스크 통합 리포트</p>', unsafe_allow_html=True)

if doi_path.exists():
    try:
        df = pd.read_csv(doi_path, encoding="utf-8-sig")
        df["재고일수"] = pd.to_numeric(df["재고일수"], errors="coerce")
        
        # 1. 30일 미만
        df_30 = df[df["재고일수"] < 30]
        st.markdown('<p class="risk-label">🚨 재고일수 30일 미만 현황</p>', unsafe_allow_html=True)
        m1, m2, m3, m4 = st.columns(4)
        with m1:
            with st.container(border=True): st.metric("전체 품목", f"{len(df_30):,} 건")
        with m2:
            with st.container(border=True): st.metric("🔴 부족 (위험)", f"{len(df_30[df_30['상태']=='부족']):,} 건")
        with m3:
            with st.container(border=True): st.metric("🟢 적정 (정상)", f"{len(df_30[df_30['상태']=='적정']):,} 건")
        with m4:
            with st.container(border=True): st.metric("🔵 과잉 (주의)", f"{len(df_30[df_30['상태']=='과잉']):,} 건")

        # 2. 30-60일 미만
        df_60 = df[(df["재고일수"] >= 30) & (df["재고일수"] < 60)]
        st.markdown('<p class="risk-label">⚠️ 재고일수 30일 이상 60일 미만 현황</p>', unsafe_allow_html=True)
        m1, m2, m3, m4 = st.columns(4)
        with m1:
            with st.container(border=True): st.metric("전체 품목", f"{len(df_60):,} 건")
        with m2:
            with st.container(border=True): st.metric("🔴 부족 (위험)", f"{len(df_60[df_60['상태']=='부족']):,} 건")
        with m3:
            with st.container(border=True): st.metric("🟢 적정 (정상)", f"{len(df_60[df_60['상태']=='적정']):,} 건")
        with m4:
            with st.container(border=True): st.metric("🔵 과잉 (주의)", f"{len(df_60[df_60['상태']=='과잉']):,} 건")

        # 3. 매출 A품목군
        master_a_path = None
        for p in Path("Datas/Master").rglob("매출A군리스트.csv"):
            master_a_path = p
            break
        
        if master_a_path:
            a_list_df = pd.read_csv(master_a_path, encoding="utf-8-sig")
            a_list_df["자재"] = a_list_df["자재"].astype(str).str.strip()
            df["자재"] = df["자재"].astype(str).str.strip()
            df_a = df[df["자재"].isin(a_list_df["자재"])]
            
            st.markdown('<p class="risk-label">📦 매출 A품목군 현황</p>', unsafe_allow_html=True)
            m1, m2, m3, m4 = st.columns(4)
            with m1:
                with st.container(border=True): st.metric("전체 품목", f"{len(df_a):,} 건")
            with m2:
                with st.container(border=True): st.metric("🔴 부족 (위험)", f"{len(df_a[df_a['상태']=='부족']):,} 건")
            with m3:
                with st.container(border=True): st.metric("🟢 적정 (정상)", f"{len(df_a[df_a['상태']=='적정']):,} 건")
            with m4:
                with st.container(border=True): st.metric("🔵 과잉 (주의)", f"{len(df_a[df_a['상태']=='과잉']):,} 건")
                
    except Exception as e:
        st.error(f"❌ 데이터 로드 중 오류 발생: {e}")
else:
    st.info(f"📂 {target_year} {target_month} {target_day} {sel_period}에 대한 리스크 데이터가 준비되지 않았습니다.")

st.divider()

# 하단 푸터
st.markdown("""
<div style="text-align: center; color: #94a3b8; font-size: 0.9rem; padding: 2rem 0;">
    © 2026 <b>DIA Dashboard System</b> | Designed for Lee Hye Jin | Data-Driven Intelligence
</div>
""", unsafe_allow_html=True)
