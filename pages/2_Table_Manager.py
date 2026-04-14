import io
import streamlit as st
import pandas as pd
from datetime import datetime

from daynight_theme import inject_theme, page_header, sidebar_branding, sidebar_nav_section, section_header

st.set_page_config(page_title="DIA Dashboard - Table Manager", layout="wide", page_icon="📋")
inject_theme()
sidebar_branding("DIA Dashboard", "v2.0")
sidebar_nav_section("Navigation")

page_header("📋 Table Manager", "업로드된 데이터를 조회하고 분석합니다")

# -----------------------------
# 1. 데이터 존재 여부 확인
# -----------------------------
all_data = st.session_state.get("dfs", {})

if not all_data:
    st.warning("아직 업로드된 데이터가 없습니다. 먼저 '데이터 업로드' 페이지에서 파일을 올려주세요.")
    st.stop()

# -----------------------------
# 2. 날짜 및 시간대 선택 UI (캘린더 위젯)
# -----------------------------
section_header("📅 데이터 조회 조건 선택", "날짜와 시간대를 선택하면 해당 기간의 데이터를 확인합니다")

col1, col2 = st.columns([3, 1])

with col1:
    # 캘린더 위젯으로 날짜 선택
    selected_date = st.date_input(
        "📅 조회할 날짜 선택",
        value=datetime.now(),
        min_value=datetime(2023, 1, 1),
        max_value=datetime(2040, 12, 31)
    )
    
    # 선택된 날짜에서 연도, 월, 일자 추출
    target_year = f"{selected_date.year}년"
    target_month = f"{selected_date.month}월"
    target_day = f"{selected_date.day}일"

with col2:
    # 오전/오후 선택
    current_hour = datetime.now().hour
    default_period = "오전" if current_hour < 12 else "오후"
    target_period = st.selectbox(
        "🕐 시간대 선택",
        options=["오전", "오후"],
        index=0 if default_period == "오전" else 1
    )

st.info(f"📍 조회 경로: **{target_year} {target_month} {target_day} {target_period}**")

# -----------------------------
# 3. 선택된 경로의 데이터 확인
# -----------------------------
# 연도 확인
if target_year not in all_data:
    st.error(f"❌ {target_year} 데이터가 없습니다.")
    st.stop()

year_data = all_data[target_year]

# 월 확인
if target_month not in year_data:
    st.error(f"❌ {target_year} {target_month} 데이터가 없습니다.")
    st.stop()

month_data = year_data[target_month]

# 일자 확인
if target_day not in month_data:
    st.error(f"❌ {target_year} {target_month} {target_day} 데이터가 없습니다.")
    st.stop()

day_data = month_data[target_day]

# 시간대 확인
if target_period not in day_data:
    st.error(f"❌ {target_year} {target_month} {target_day} {target_period} 데이터가 없습니다.")
    st.stop()

period_files = day_data[target_period]

if len(period_files) == 0:
    st.error(f"❌ {target_year} {target_month} {target_day} {target_period}에 파일이 없습니다.")
    st.stop()

# -----------------------------
# 4. 파일 선택
# -----------------------------
st.divider()
file_list = list(period_files.keys())
selected_file = st.selectbox(
    f"📄 파일 선택 (총 {len(file_list)}개)",
    file_list
)

# 최종적으로 선택된 데이터프레임 가져오기
df = period_files[selected_file]

# -----------------------------
# 5. 데이터 요약 (Metric)
# -----------------------------
section_header(f"📊 {target_year} {target_month} {target_day} {target_period}", selected_file)
c1, c2, c3 = st.columns(3)
c1.metric("Rows", f"{len(df):,}")
c2.metric("Cols", f"{df.shape[1]:,}")
c3.metric("Missing(%)", f"{(df.isna().mean().mean() * 100):.1f}%")

# -----------------------------
# 6. 검색 및 테이블 표시
# -----------------------------
section_header("📄 데이터 상세")
search = st.text_input(f"🔍 빠른 검색 (행 필터링)")
view = df
if search:
    # 모든 컬럼을 문자열로 바꿔서 검색어가 포함된 행만 추출
    mask = df.astype(str).apply(lambda row: row.str.contains(search, case=False, na=False)).any(axis=1)
    view = df[mask]

st.dataframe(view, use_container_width=True, height=500)

with st.expander("🧾 전체 컬럼명 확인", expanded=False):
    st.write(list(df.columns))

# -----------------------------
# 7. 다운로드
# -----------------------------
st.write("---")
d1, d2, _ = st.columns([1, 1, 2])
with d1:
    csv_bytes = df.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        label="⬇️ CSV 다운로드", 
        data=csv_bytes, 
        file_name=f"{target_year}_{target_month}_{target_day}_{target_period}_{selected_file}.csv", 
        mime="text/csv"
    )

with d2:
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="processed")
    st.download_button(
        label="⬇️ Excel 다운로드",
        data=buf.getvalue(),
        file_name=f"{target_year}_{target_month}_{target_day}_{target_period}_{selected_file}_processed.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

