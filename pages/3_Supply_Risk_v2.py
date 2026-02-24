import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
from pathlib import Path
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="DIA Dashboard - Supply Risk", layout="wide")

# -----------------------------
# 🎨 커스텀 CSS (Aesthetics)
# -----------------------------
st.markdown("""
    <style>
    /* 메인 타이틀 디자인 */
    .main-title {
        font-size: 3.5rem !important;
        font-weight: 800 !important;
        background: linear-gradient(90deg, #1E3A8A, #3B82F6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem !important;
        text-align: left;
    }
    
    /* 섹션 헤더 스타일 */
    .section-header {
        font-size: 1.8rem !important;
        font-weight: 700 !important;
        color: #1e293b !important;
        margin-top: 1.5rem !important;
        margin-bottom: 1rem !important;
        padding-left: 0.5rem;
        border-left: 5px solid #3b82f6;
    }

    /* 카드 컨테이너 스타일 보정 */
    div[data-testid="stVerticalBlock"] > div[style*="border: 1px solid"] {
        border-radius: 12px !important;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03) !important;
    }
    
    /* 사이드바 여백 조정 */
    .block-container {
        padding-top: 2rem !important;
    }
    </style>
""", unsafe_allow_html=True)

st.markdown('<h1 class="main-title">⚠️ Supply Risk Analysis</h1>', unsafe_allow_html=True)

# -----------------------------
# 날짜 및 시간대 선택 UI
# -----------------------------
st.divider()
with st.container(border=True):
    st.subheader("📅 데이터 조회 조건 선택")

    col1, col2 = st.columns([3, 1])

    with col1:
        selected_date = st.date_input(
            "📅 조회할 날짜 선택",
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

    st.info(f"📍 조회 경로: **{target_year} {target_month} {target_day} {target_period}**")

# ============================================================
# 🚨 재고일수 30일 미만 현황 (DayOfInventory 기반)
# ============================================================
#st.divider()

# ── DayOfInventory.csv 로드 (디스크 우선 → 세션 fallback) ──
doi_df = None

# 1) 디스크에서 읽기 시도
doi_path = (
    Path("Datas")
    / "DailyData"
    / target_year
    / target_month
    / target_day
    / target_period
    / "DayOfInventory.csv"
)

if doi_path.exists():
    try:
        doi_df = pd.read_csv(doi_path, encoding="utf-8-sig")
    except Exception as e:
        st.warning(f"⚠️ DayOfInventory.csv 파일 읽기 실패: {e}")

# 2) 세션 state에서 fallback
if doi_df is None:
    session_period = (
        st.session_state.get("dfs", {})
        .get(target_year, {})
        .get(target_month, {})
        .get(target_day, {})
        .get(target_period, {})
    )
    if "DayOfInventory.csv" in session_period:
        doi_df = session_period["DayOfInventory.csv"].copy()

# ── 데이터 처리 및 표시 ──
if doi_df is None:
    st.info(
        f"📂 `{doi_path}` 파일이 없습니다.\n\n"
        "먼저 **데이터 업로드** 페이지에서 **품절현황조회** 파일을 업로드하면 자동으로 생성됩니다."
    )
else:
    if "재고일수" not in doi_df.columns:
        st.error("❌ DayOfInventory.csv에 '재고일수' 컬럼이 없습니다.")
    else:
        # 숫자 변환 (문자열로 저장된 경우 대비)
        doi_df["재고일수"] = pd.to_numeric(doi_df["재고일수"], errors="coerce")

        # ----------------------------------------------------
        # 리스크 섹션 표시용 헬퍼 함수 (시각화 함수 테이블)
        # ----------------------------------------------------
        def display_risk_section(base_df, title, key_suffix, is_60d=False, custom_metric_label=None, show_treemap=False):
            with st.container(border=True):
                st.markdown(f'<p class="section-header">{title}</p>', unsafe_allow_html=True)

                if base_df.empty:
                    st.success(f"✅ {title}에 해당하는 자재가 없습니다!")
                    return

                # 1. 상세 필터
                f_col1, f_col2, f_col3, f_col4 = st.columns(4)
                
                with f_col1:
                    mat_types = ["전체"] + sorted(base_df["자재 유형"].dropna().unique().tolist()) if "자재 유형" in base_df.columns else ["전체"]
                    sel_mat_type = st.selectbox("📦 자재 유형", mat_types, key=f"mat_{key_suffix}")
                
                with f_col2:
                    if "플랜트" in base_df.columns:
                        base_df["플랜트"] = base_df["플랜트"].astype(str)
                    sel_plant_label = st.selectbox("🏭 플랜트", ["전체", "향남 (1210)", "오송 (1230)"], key=f"plant_{key_suffix}")
                    sel_plant_val = "1210" if "향남" in sel_plant_label else ("1230" if "오송" in sel_plant_label else None)
                
                with f_col3:
                    biz_list = ["전체"] + sorted(base_df["사업부"].dropna().unique().tolist()) if "사업부" in base_df.columns else ["전체"]
                    sel_biz = st.selectbox("🏢 사업부", biz_list, key=f"biz_{key_suffix}")
                
                with f_col4:
                    search_query = st.text_input("🔍 자재명/코드 검색", "", key=f"search_{key_suffix}")

                # 필터 적용
                filtered_df = base_df.copy()
                if sel_mat_type != "전체": filtered_df = filtered_df[filtered_df["자재 유형"] == sel_mat_type]
                if sel_plant_val: filtered_df = filtered_df[filtered_df["플랜트"] == sel_plant_val]
                if sel_biz != "전체": filtered_df = filtered_df[filtered_df["사업부"] == sel_biz]
                if search_query:
                    q = search_query.strip().lower()
                    filtered_df = filtered_df[
                        filtered_df["자재"].astype(str).str.contains(q, case=False) |
                        filtered_df["자재명"].astype(str).str.contains(q, case=False)
                    ]

                st.divider()

                # 2. 스코어 카드
                if is_60d:
                    sc1, sc2, sc3, sc4 = st.columns(4)
                else:
                    sc1, sc2, sc3 = st.columns(3)
                
                total_cnt = len(filtered_df)
                deficit_cnt = len(filtered_df[filtered_df["상태"] == "부족"])
                optimal_cnt = len(filtered_df[filtered_df["상태"] == "적정"])
                excess_cnt = len(filtered_df[filtered_df["상태"] == "과잉"])

                main_metric_label = custom_metric_label if custom_metric_label else ("⚠️ 30-60일 미만" if is_60d else "🚨 30일 미만")
                
                with sc1:
                    with st.container(border=True):
                        st.metric(main_metric_label, f"{total_cnt:,} 건")
                
                with sc2:
                    with st.container(border=True):
                        st.metric("🔴 부족 자재", f"{deficit_cnt:,} 건")
                        
                if is_60d:
                    with sc3:
                        with st.container(border=True):
                            st.metric("🟢 적정 자재", f"{optimal_cnt:,} 건")
                    with sc4:
                        with st.container(border=True):
                            st.metric("🔵 과잉 자재", f"{excess_cnt:,} 건")
                else:
                    with sc3:
                        with st.container(border=True):
                            st.metric("🟢 적정 자재", f"{optimal_cnt:,} 건")

                #st.divider()

                # 3. 데이터 표시 및 추가 필터 (상태별 보기)
                if filtered_df.empty:
                    st.info("조건에 해당하는 데이터가 없습니다.")
                    return

                # 초기 display_df 생성 (정렬 및 컬럼 순서)
                display_df = filtered_df.sort_values("재고일수", ascending=True).reset_index(drop=True)
                target_order = ["상태", "자재", "자재명", "자재 유형", "플랜트", "사업부", "재고일수", "min", "max", "당월출하", "3개월 평균출하", "전월출하", "전전월출하", "주문가능량(이동포함)"]
                display_df = display_df[[c for c in target_order if c in display_df.columns] + [c for c in display_df.columns if c not in target_order]].fillna("")

                # 레이아웃 분할 (트리맵 표시 여부에 따라)
                if show_treemap:
                    tab_col, tree_col = st.columns([1, 1], gap="medium")
                else:
                    tab_col = st.container()

                # --- [좌측: 상세 내역 및 필터] ---
                with tab_col:
                    # 상태 필터 (헤더 바로 아래 배치, 라벨 숨김)
                    status_options = ["전체", "부족", "적정", "과잉"]
                    sel_status_view = st.radio("상태 필터", status_options, horizontal=True, key=f"status_view_{key_suffix}", label_visibility="collapsed")

                    # 상태 필터 적용
                    table_display_df = display_df.copy()
                    if sel_status_view != "전체":
                        table_display_df = table_display_df[table_display_df["상태"] == sel_status_view].reset_index(drop=True)

                    # 데이터 보정 및 포맷팅 (표현용)
                    # 1) 3개월 평균출하 반내림 (Floor)
                    if "3개월 평균출하" in table_display_df.columns:
                        table_display_df["3개월 평균출하"] = pd.to_numeric(table_display_df["3개월 평균출하"], errors="coerce").fillna(0).apply(np.floor)

                    # 2) 모든 숫자 컬럼 정수화 (소수점 제거)
                    cols_to_convert = table_display_df.select_dtypes(include=[np.number]).columns.tolist()
                    for c in ["min", "max", "당월출하", "전월출하", "전전월출하", "주문가능량(이동포함)"]:
                        if c in table_display_df.columns and c not in cols_to_convert:
                            cols_to_convert.append(c)

                    for col in cols_to_convert:
                        table_display_df[col] = pd.to_numeric(table_display_df[col], errors="coerce").fillna(0).astype(int)

                    # None 값 빈 문자열로 변환 (화면 표시용)
                    table_display_df = table_display_df.fillna("")

                    # 스타일링 재적용
                    styled_df = table_display_df.style.map(lambda v: "background-color: #FFCDD2; color: black; border: 1px solid black" if v == "부족" else
                                                     ("background-color: #C8E6C9; color: black; border: 1px solid black" if v == "적정" else
                                                      ("background-color: #BBDEFB; color: black; border: 1px solid black" if v == "과잉" else "")), subset=["상태"])
                    
                    static_gray_cols = [c for c in ["자재", "자재명", "자재 유형", "플랜트", "사업부"] if c in table_display_df.columns]
                    if static_gray_cols:
                        styled_df = styled_df.set_properties(subset=static_gray_cols, **{'background-color': '#F5F5F5'})
                    
                    if "재고일수" in table_display_df.columns:
                        styled_df = styled_df.set_properties(subset=["재고일수"], **{'background-color': '#FFF9C4'})
                        styled_df = styled_df.map(lambda v: "color: red; font-weight: bold;", subset=["재고일수"])

                    # 전체 Bold 및 글자 크기 조정
                    styled_df = styled_df.set_properties(**{'font-weight': 'bold', 'color': 'black', 'font-size': '16px'})
                    
                    styled_df = styled_df.set_table_styles([
                        {'selector': 'th', 'props': [
                            ('border', '2px solid black !important'), 
                            ('background-color', '#f0f2f6'), 
                            ('color', 'black !important'), 
                            ('font-weight', '800 !important'),
                            ('font-size', '17px !important')
                        ]},
                        {'selector': 'td', 'props': [('border', '1px solid black !important')]}
                    ])

                    st.dataframe(styled_df, use_container_width=True, height=600)

                    # 다운로드
                    csv = table_display_df.to_csv(index=False).encode("utf-8-sig")
                    st.download_button("⬇️ CSV 다운로드", csv, f"risk_{key_suffix}.csv", "text/csv", key=f"dl_{key_suffix}")

                # --- [우측: 트리맵 시각화 (요청 시)] ---
                if show_treemap:
                    with tree_col:
                        # 요청 이미지 스타일의 상단 요약 (가운데 정렬, 테두리 제거 및 사이즈 축소)
                        st.markdown(
                            f"""
                            <div style="text-align: center; margin-bottom: 20px; background-color: #f8f9fa; padding: 5px; border-radius: 10px;">
                                <h1 style="color: #1E88E5; font-size: 40px; margin-bottom: 0;">{len(display_df):,}개</h1>
                                <p style="font-size: 16px; color: #666; font-weight: bold;">매출 A품목군 현황</p>
                            </div>
                            """, 
                            unsafe_allow_html=True
                        )
                        
                        # 트리맵용 데이터 준비 (전체 display_df 사용)
                        plot_df = display_df.copy()
                        
                        # 툴팁용 상태 텍스트 가공
                        def get_status_text(s):
                            if s == "부족": return "위험 (부족)"
                            if s == "적정": return "정상 (적정)"
                            if s == "과잉": return "과다 (과잉)"
                            return s
                        plot_df["status_display"] = plot_df["상태"].apply(get_status_text)
                        
                        # 색상 맵핑
                        color_map = {
                            "부족": "#f44336", "주의": "#ff9800", "적정": "#4caf50", "과잉": "#2196f3"
                        }
                        
                        size_col = "3개월 평균출하" if "3개월 평균출하" in plot_df.columns else "당월출하"
                        if size_col in plot_df.columns:
                            plot_df["size_val"] = pd.to_numeric(plot_df[size_col], errors="coerce").fillna(0).apply(lambda x: max(x, 1))
                        else:
                            plot_df["size_val"] = 1
                        
                        plot_df["상태"] = plot_df["상태"].fillna("적정")
                        
                        fig = px.treemap(
                            plot_df,
                            path=["자재명"],
                            values="size_val",
                            color="상태",
                            color_discrete_map=color_map,
                            custom_data=["자재", "자재명", "status_display", "재고일수", "전월출하", "3개월 평균출하"]
                        )
                        
                        fig.update_traces(
                            texttemplate="<b>%{label}</b><br>%{customdata[3]}일",
                            textfont=dict(size=16, color="white"),
                            hovertemplate="""<b>%{customdata[1]}</b><br>전월출하: %{customdata[4]:,}<br>재고일수: %{customdata[3]}일<br>상태: %{customdata[2]}<extra></extra>""",
                            marker=dict(line=dict(width=1, color='white'))
                        )
                        
                        fig.update_layout(
                            margin=dict(t=0, l=0, r=0, b=0), 
                            height=550,
                            hoverlabel=dict(bgcolor="white", font_size=16, font_family="serif", bordercolor="#ddd"),
                            uniformtext=dict(minsize=12, mode='show')
                        )
                        st.plotly_chart(fig, use_container_width=True)

        # ── 실제 섹션 렌더링 ──
        # (1) 30일 미만
        base_30 = doi_df[doi_df["재고일수"] < 30].copy()
        display_risk_section(base_30, "🚨 재고일수 30일 미만 현황", "risk30")

        st.write("") # 간격

        # (2) 30-60일 모니터링
        base_60 = doi_df[(doi_df["재고일수"] >= 30) & (doi_df["재고일수"] < 60)].copy()
        display_risk_section(base_60, "⚠️ 재고일수 30일 이상 60일 미만 현황", "risk60", is_60d=True)

        st.divider()

        # (3) 매출 A품목군 현황
        # ── 매출A군리스트.csv 로드 ──
        a_group_list_df = None
        # Master 폴더에서 검색 (유연한 경로 대응을 위해 glob 사용 권장하나 여기선 우선 탐색된 경로 기반)
        # 2026/1분기 등 가변적일 수 있으므로 상위에서 찾기 시도
        master_root = Path("Datas") / "Master"
        a_group_path = list(master_root.rglob("매출A군리스트.csv"))

        if a_group_path:
            try:
                a_group_list_df = pd.read_csv(a_group_path[0], encoding="utf-8-sig")
            except Exception as e:
                st.warning(f"⚠️ 매출A군리스트.csv 파일 읽기 실패: {e}")

        if a_group_list_df is not None and not a_group_list_df.empty:
            if "자재" in a_group_list_df.columns:
                # 자재 코드 매칭 (문자열 타입 일치 권장)
                a_group_list_df["자재"] = a_group_list_df["자재"].astype(str).str.strip()
                doi_df_copy = doi_df.copy()
                doi_df_copy["자재"] = doi_df_copy["자재"].astype(str).str.strip()
                
                # A군 리스트에 있는 자재만 필터링
                a_group_doi_df = doi_df_copy[doi_df_copy["자재"].isin(a_group_list_df["자재"])].copy()
                
                display_risk_section(
                    a_group_doi_df, 
                    "📊 매출 A품목군 현황 (전체)", 
                    "risk_a_group", 
                    is_60d=True, 
                    custom_metric_label="📦 전체 A품목",
                    show_treemap=True
                )
            else:
                st.error("❌ 매출A군리스트.csv에 '자재' 컬럼이 없습니다.")
        else:
            st.info("📂 `매출A군리스트.csv` 파일을 찾을 수 없거나 데이터가 비어있습니다.")

