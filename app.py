from __future__ import annotations

import streamlit as st

st.set_page_config(
    page_title="통계적 추정 수업",
    layout="centered",
    initial_sidebar_state="expanded",
)

pg = st.navigation(
    [
        st.Page("pages/1_모평균과_표본평균.py", title="1. 모평균과 표본평균", default=True),
        st.Page("pages/2_표본평균의_분포.py", title="2. 표본평균의 분포"),
        st.Page("pages/3_모평균의_추정과_신뢰구간.py", title="3. 모평균의 추정과 신뢰구간"),
        st.Page("pages/4_형성평가_및_마무리.py", title="4. 형성평가 및 마무리"),
    ]
)
pg.run()
