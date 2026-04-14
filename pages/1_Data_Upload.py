import streamlit as st
import pandas as pd
import io
from datetime import datetime
from pathlib import Path

from utils import (
    preprocess_df,
    extract_table_any_excel,
    load_csv_any_encoding,
    parse_html_tables,
    read_excel_with_smart_header
)
from daynight_theme import inject_theme, page_header, sidebar_branding, sidebar_nav_section, section_header

st.set_page_config(page_title="DIA Dashboard - Data Upload", layout="wide", page_icon="📥")
inject_theme()
sidebar_branding("DIA Dashboard", "v2.0")
sidebar_nav_section("Navigation")

page_header("📥 Data Upload", "기준정보 및 일별 데이터를 업로드하고 관리합니다")

# ============================================================
# 섹션 1: Master 및 기준정보 업로드
# ============================================================
section_header("📂 기준정보 업로드", "매출A군 리스트, 적정재고기준 등 기준 데이터를 등록합니다")

tab1, tab2 = st.tabs(["매출A군 리스트 (분기별)", "적정재고기준 (월별)"])

# -------------------------------------------------------
# 탭 1: 매출A군 리스트 (연도/분기)
# -------------------------------------------------------
with tab1:
    st.markdown("##### 1️⃣ 매출A군 리스트 업로드")
    st.info("저장 경로: `Datas/Master/{연도}/{분기}/매출A군리스트.csv`")
    
    c1, c2 = st.columns(2)
    with c1:
        sa_year = st.selectbox("📅 연도", [str(y) for y in range(2023, 2041)], index=datetime.now().year - 2023, key="sa_year")
    with c2:
        sa_quarter = st.selectbox("📊 분기", ["1분기", "2분기", "3분기", "4분기"], key="sa_quarter")
        
    sa_file = st.file_uploader("매출A군 리스트 업로드", type=["xlsx", "xls", "csv"], key="sa_uploader")
    
    if st.button("💾 매출A군 저장", key="btn_sa"):
        if not sa_file:
            st.warning("파일을 선택해주세요.")
        else:
            if "매출a군" not in sa_file.name.lower().replace(" ", ""):
                st.error("파일명에 '매출A군'이 포함되어야 합니다.")
            else:
                try:
                    file_bytes = sa_file.read()
                    if sa_file.name.lower().endswith(".csv"):
                        df = load_csv_any_encoding(file_bytes)
                    else:
                        xls = pd.ExcelFile(io.BytesIO(file_bytes))
                        df = pd.read_excel(io.BytesIO(file_bytes), sheet_name=xls.sheet_names[0], header=0, dtype=str)
                    
                    # 전처리: 자재 컬럼 필수
                    if "자재" in df.columns:
                        df = df[df["자재"].notna() & (df["자재"].astype(str).str.strip() != "")]
                        keep_cols = ["내역", "자재", "자재 내역", "사업부"]
                        existing_cols = [c for c in keep_cols if c in df.columns]
                        df = df[existing_cols]
                        
                        save_dir = Path("Datas") / "Master" / sa_year / sa_quarter
                        save_dir.mkdir(parents=True, exist_ok=True)
                        save_path = save_dir / "매출A군리스트.csv"
                        df.to_csv(save_path, index=False, encoding="utf-8-sig")
                        st.success(f"✅ 저장 완료: `{save_path}`")
                    else:
                        st.error("❌ '자재' 컬럼이 없습니다.")
                except Exception as e:
                    st.error(f"오류 발생: {e}")

# -------------------------------------------------------
# 탭 2: 적정재고기준 (연도/월)
# -------------------------------------------------------
with tab2:
    st.markdown("##### 2️⃣ 적정재고기준 업로드")
    st.info("저장 경로: `Datas/MonthData/{연도}/{월}/적정재고기준.csv`")
    
    c1, c2 = st.columns(2)
    with c1:
        os_year = st.selectbox("📅 연도", [str(y) for y in range(2023, 2041)], index=datetime.now().year - 2023, key="os_year")
    with c2:
        os_month = st.selectbox("🌙 월", [f"{m}월" for m in range(1, 13)], index=datetime.now().month - 1, key="os_month")
        
    os_file = st.file_uploader("적정재고기준 업로드", type=["xlsx", "xls", "csv"], key="os_uploader")
    
    if st.button("💾 적정재고기준 저장", key="btn_os"):
        if not os_file:
            st.warning("파일을 선택해주세요.")
        else:
            if "적정재고" not in os_file.name.lower().replace(" ", ""):
                st.error("파일명에 '적정재고'가 포함되어야 합니다.")
            else:
                try:
                    file_bytes = os_file.read()
                    if os_file.name.lower().endswith(".csv"):
                        df = load_csv_any_encoding(file_bytes)
                    else:
                        xls = pd.ExcelFile(io.BytesIO(file_bytes))
                        df = pd.read_excel(io.BytesIO(file_bytes), sheet_name=xls.sheet_names[0], header=0, dtype=str)
                    
                    save_dir = Path("Datas") / "MonthData" / os_year / os_month
                    save_dir.mkdir(parents=True, exist_ok=True)
                    save_path = save_dir / "적정재고기준.csv"
                    df.to_csv(save_path, index=False, encoding="utf-8-sig")
                    st.success(f"✅ 저장 완료: `{save_path}`")
                    
                    with st.expander("미리보기"):
                        st.dataframe(df.head(), use_container_width=True)
                        
                except Exception as e:
                    st.error(f"오류 발생: {e}")

st.divider()

# ============================================================
# 섹션 2: 일반 데이터 업로드 (날짜 / 시간대별 세션 저장)
# ============================================================
section_header("📥 일별 데이터 업로드", "엑셀/CSV 파일을 날짜별로 업로드하여 세션에 저장합니다")
st.markdown(
    """
- 엑셀/CSV 파일을 업로드하면 **연도별/월/일/시간대** 폴더에 데이터를 분류하여 세션에 저장합니다.
"""
)

with st.container(border=True):
    # 파일 업로더
    uploaded_files = st.file_uploader(
        "엑셀/CSV 업로드 (.xlsx / .xls / .csv) — 개수 제한 없음",
        type=["xlsx", "xls", "csv"],
        accept_multiple_files=True,
        key="general_uploader"
    )

    # 날짜 및 시간대 선택 UI
    col1, col2 = st.columns([3, 1])

    with col1:
        selected_date = st.date_input(
            "📅 데이터 기준 날짜 선택",
            value=datetime.now(),
            min_value=datetime(2023, 1, 1),
            max_value=datetime(2040, 12, 31)
        )
        target_year = f"{selected_date.year}년"
        target_month = f"{selected_date.month}월"
        target_day = f"{selected_date.day}일"

    with col2:
        current_hour = datetime.now().hour
        default_period = "오전" if current_hour < 12 else "오후"
        target_period = st.selectbox(
            "🕐 시간대 선택",
            options=["오전", "오후"],
            index=0 if default_period == "오전" else 1
        )

    st.info(f"📍 현재 설정: **{target_year} {target_month} {target_day} {target_period}** 폴더에 저장됩니다.")

# -----------------------------
# 세션 저장소 초기화 (4단 계층형)
# -----------------------------
if "dfs" not in st.session_state:
    st.session_state["dfs"] = {}

if target_year not in st.session_state["dfs"]:
    st.session_state["dfs"][target_year] = {}
if target_month not in st.session_state["dfs"][target_year]:
    st.session_state["dfs"][target_year][target_month] = {}
if target_day not in st.session_state["dfs"][target_year][target_month]:
    st.session_state["dfs"][target_year][target_month][target_day] = {}
if target_period not in st.session_state["dfs"][target_year][target_month][target_day]:
    st.session_state["dfs"][target_year][target_month][target_day][target_period] = {}

if not uploaded_files:
    # 세션 데이터 요약은 파일 없어도 보여줌
    with st.expander("📦 전체 저장 데이터 내역 확인", expanded=False):
        all_dfs = st.session_state.get("dfs", {})
        if not all_dfs:
            st.write("데이터가 없습니다.")
        else:
            summary_data = []
            for year, months in all_dfs.items():
                if isinstance(months, dict):
                    for month, days in months.items():
                        if isinstance(days, dict):
                            for day, periods in days.items():
                                if isinstance(periods, dict):
                                    for period, files in periods.items():
                                        if isinstance(files, dict):
                                            for filename, df in files.items():
                                                summary_data.append({
                                                    "연도": year, "월": month, "일자": day,
                                                    "시간대": period, "파일명": filename,
                                                    "Rows": len(df) if hasattr(df, '__len__') else 0,
                                                    "Cols": df.shape[1] if hasattr(df, 'shape') else 0
                                                })
            if summary_data:
                st.dataframe(pd.DataFrame(summary_data), use_container_width=True)
    st.stop()

errors = []

# -----------------------------
# 핵심 로딩 함수
# -----------------------------
@st.cache_data(show_spinner=False)
def load_file_bytes(file_bytes: bytes, filename: str):
    """
    반환 형태:
    - 단일 시트 → {"파일명": DataFrame}
    - 다중 시트 → {"파일명_시트명": DataFrame, ...}
    """
    lower = filename.lower()
    result = {}

    if lower.endswith(".csv"):
        df = load_csv_any_encoding(file_bytes)
        #df = preprocess_df(df)
        result[filename] = df
        return result

    if lower.endswith((".xlsx", ".xls")):
        try:
            xls = pd.ExcelFile(io.BytesIO(file_bytes))
            for sheet_name in xls.sheet_names:
                df = read_excel_with_smart_header(file_bytes, sheet_name=sheet_name, scan_rows=80)
                #df = preprocess_df(df)
                base = filename.replace(".xlsx", "").replace(".xls", "")
                new_name = f"{base}_{sheet_name}.xlsx"
                result[new_name] = df
            return result
        except Exception:
            df = parse_html_tables(file_bytes)
            #df = preprocess_df(df)
            result[filename] = df
            return result

    raise ValueError(f"지원하지 않는 파일 형식: {filename}")

# -----------------------------
# 맵핑할 때, 자재코드 정규화
# -----------------------------
def normalize_mat_code(s: pd.Series) -> pd.Series:
    s = s.astype(str).str.strip()
    s = s.str.replace(r"\.0$", "", regex=True)   # 9300492.0 -> 9300492
    s = s.str.replace(r"\s+", "", regex=True)    # 공백 제거
    return s

# -----------------------------
# 로드 실행 버튼
# -----------------------------
with st.container(border=True):
    st.write("업로드된 파일을 읽어 DataFrame으로 변환합니다. (브라우저 세션 동안 유지)")

    if st.button("✅ 업로드 파일 로드"):
        with st.spinner("파일 로딩 중..."):
            for f in uploaded_files:
                try:
                    loaded = load_file_bytes(f.getvalue(), f.name)
                    for new_filename, df in loaded.items():
                        st.session_state["dfs"][target_year][target_month][target_day][target_period][new_filename] = df
                except Exception as e:
                    errors.append((f.name, str(e)))

        if errors:
            st.error("일부 파일 로딩 실패")
            for name, msg in errors:
                st.write(f"- **{name}**: {msg}")
        else:
            st.success("모든 파일 로딩 완료!")

            # -------------------------------------------------------
            # 🔥 품절현황조회 자동 처리 로직
            # -------------------------------------------------------
            def month_to_quarter(month_str: str) -> str:
                """'n월' 문자열을 '1분기'~'4분기'로 변환"""
                m = int(month_str.replace("월", ""))
                return f"{(m - 1) // 3 + 1}분기"

            current_files = st.session_state["dfs"][target_year][target_month][target_day][target_period]

            # 파일명에 '품절현황조회' 포함 여부 탐색
            shortage_key = next(
                (k for k in current_files if "품절현황조회" in k),
                None
            )

            if shortage_key:
                with st.spinner("📊 품절현황조회 자동 처리 중..."):
                    try:
                        raw_df = current_files[shortage_key].copy()

                        # (2) 필요 컬럼 추출
                        wanted_cols = [
                            "자재", "자재명", "자재 유형", "플랜트",
                            "재고일수", "당월출하", "3개월 평균출하",
                            "전전월출하", "전월출하", "주문가능량(이동포함)"
                        ]
                        existing = [c for c in wanted_cols if c in raw_df.columns]
                        missing_cols = [c for c in wanted_cols if c not in raw_df.columns]
                        if missing_cols:
                            st.warning(f"⚠️ 아래 컬럼이 없어 제외됩니다: {missing_cols}")

                        shortage_df = raw_df[existing].copy()

                        # (3) [수정됨] 해당 월의 적정재고기준.csv 로드 (MonthData 경로)
                        # 경로: Datas/MonthData/{연도}/{월}/적정재고기준.csv
                        year_num = target_year.replace("년", "")
                        master_path = (
                            Path("Datas") / "MonthData" / year_num / target_month / "적정재고기준.csv"
                        )

                        if not master_path.exists():
                            st.warning(
                                f"⚠️ 적정재고기준.csv 파일을 찾을 수 없습니다.\n"
                                f"경로: `{master_path}`\n"
                                f"상단 '기준정보 업로드' > '적정재고기준 (월별)' 탭에서 파일을 먼저 등록해주세요."
                            )
                        else:
                            master_df = pd.read_csv(master_path, encoding="utf-8-sig", dtype=str, keep_default_na=False)
                            #master_df = preprocess_df(master_df)

                            # (4) 자재 코드 기준 매핑 (적정재고기준의 '자재 내역' → 품절 df의 '자재')
                            # 매핑할 컬럼 확인
                            map_cols = ["내역", "사업부", "min", "max"]
                            available_map = [c for c in map_cols if c in master_df.columns]
                            missing_map = [c for c in map_cols if c not in master_df.columns]
                            if missing_map:
                                st.warning(f"⚠️ 적정재고기준에 아래 컬럼이 없습니다: {missing_map}")

                            if "자재" not in master_df.columns:
                                st.error("❌ 적정재고기준.csv에 '자재' 컬럼이 없습니다. 매핑을 건너뜁니다.")
                            else:
                                # 자재 컬럼 str 변환 후 정규화 → merge 키 생성
                                # (중요) master_df도 전처리 한번 태우기 (컬럼 공백/이상문자 방지)
                                #master_df = preprocess_df(master_df)
                                master_df["_key"] = normalize_mat_code(master_df["자재"])
                                shortage_df["_key"] = normalize_mat_code(shortage_df["자재"])

                                merge_cols = ["_key"] + available_map
                                merged_df = shortage_df.merge(
                                    master_df[merge_cols].drop_duplicates("_key"),
                                    how="inner"
                                ).drop(columns=["_key"])

                                # (4-1) '상태' 컬럼 추가 (부족 / 적정 / 과잉)
                                # 숫자형 변환 (오류 시 NaN)
                                for col in ["재고일수", "min", "max"]:
                                    if col in merged_df.columns:
                                        merged_df[col] = pd.to_numeric(merged_df[col], errors="coerce")

                                def classify_status(row):
                                    days = row.get("재고일수")
                                    mn = row.get("min")
                                    mx = row.get("max")
                                    
                                    if pd.isna(days):
                                        return ""
                                    
                                    has_min = not pd.isna(mn)
                                    has_max = not pd.isna(mx)

                                    # 둘 다 없으면 계산 불가
                                    if not has_min and not has_max:
                                        return ""

                                    # Min 기준 미달이면 부족
                                    if has_min and days < mn:
                                        return "부족"
                                    
                                    # Max 기준 초과면 과잉
                                    if has_max and days > mx:
                                        return "과잉"
                                    
                                    # 그 외는 적정 (min 이상 or max 이하)
                                    return "적정"

                                merged_df["상태"] = merged_df.apply(classify_status, axis=1)

                                # (5) DayOfInventory.csv 저장
                                # 경로: Datas/DailyData/{연도}/{월}/{일}/{시간대}/DayOfInventory.csv
                                save_dir = (
                                    Path("Datas")
                                    / "DailyData"
                                    / target_year
                                    / target_month
                                    / target_day
                                    / target_period
                                )
                                save_dir.mkdir(parents=True, exist_ok=True)
                                save_path = save_dir / "DayOfInventory.csv"
                                merged_df.to_csv(save_path, index=False, encoding="utf-8-sig")

                                # 세션에도 저장 (다른 페이지에서 즉시 사용 가능)
                                current_files["DayOfInventory.csv"] = merged_df

                                st.success(f"✅ DayOfInventory.csv 저장 완료!")
                                st.info(f"💾 저장 경로: `{save_path}`  |  {len(merged_df):,}행, {merged_df.shape[1]}열")

                                with st.expander("📋 DayOfInventory.csv 미리보기 (상위 10행)"):
                                    st.dataframe(merged_df.head(10), use_container_width=True)

                    except Exception as e:
                        st.error(f"❌ 품절현황조회 처리 중 오류: {e}")

# -----------------------------
# 현재 세션 DF 요약
# -----------------------------
# with st.expander("📦 전체 저장 데이터 내역 확인", expanded=False):
#     all_dfs = st.session_state.get("dfs", {})
#     if not all_dfs:
#         st.write("데이터가 없습니다.")
#     else:
#         summary_data = []
#         for year, months in all_dfs.items():
#             if isinstance(months, dict):
#                 for month, days in months.items():
#                     if isinstance(days, dict):
#                         for day, periods in days.items():
#                             if isinstance(periods, dict):
#                                 for period, files in periods.items():
#                                     if isinstance(files, dict):
#                                         for filename, df in files.items():
#                                             summary_data.append({
#                                                 "연도": year, "월": month, "일자": day,
#                                                 "시간대": period, "파일명": filename,
#                                                 "Rows": len(df) if hasattr(df, '__len__') else 0,
#                                                 "Cols": df.shape[1] if hasattr(df, 'shape') else 0
#                                             })
#         if summary_data:
#             st.dataframe(pd.DataFrame(summary_data), use_container_width=True)