from __future__ import annotations

from typing import Optional

import numpy as np
import streamlit as st

from ui_common import render_header, show_feedback

render_header(
    "1. 모평균과 표본평균",
    "모집단에서 표본을 임의추출하여 표본평균을 구하고, 모평균과의 관계를 알아봅시다.",
)

# 양궁 선수 4명의 1발 점수 (합계 32점 -> 모평균 m = 8점)
SCORES = [6, 7, 9, 10]
POP_MEAN = 8.0


def parse_float(raw: str) -> Optional[float]:
    s = raw.strip().replace("점", "").replace(" ", "")
    if not s:
        return None
    try:
        return float(s)
    except ValueError:
        return None


def draw_two_players(exclude: Optional[list[int]] = None) -> list[int]:
    rng = np.random.default_rng()
    for _ in range(10):
        idx = sorted(int(i) for i in rng.choice(len(SCORES), size=2, replace=False))
        if exclude is None or idx != exclude:
            return idx
    return [0, 2]


if "p1_step1_done" not in st.session_state:
    st.session_state["p1_step1_done"] = False
if "p1_step2_done" not in st.session_state:
    st.session_state["p1_step2_done"] = False
if "p1_picked" not in st.session_state:
    # 첫 추출: 1번(6점), 3번(9점) -> 표본평균 7.5점 (모평균 8점과 약간 다른 값)
    st.session_state["p1_picked"] = [0, 2]
if "p1_history" not in st.session_state:
    st.session_state["p1_history"] = []

# ---------------------------------------------------------------------------
# 도입 문제: 양궁 선수 4명의 점수
# ---------------------------------------------------------------------------
st.markdown('<div class="sub-heading">생각 열기</div>', unsafe_allow_html=True)
st.markdown(
    "다음은 양궁 선수 4명이 한 발씩 쏜 점수(10점 만점)를 나타낸 표입니다."
)

st.markdown(
    "| 선수 번호 | 1 | 2 | 3 | 4 |\n"
    "| :---: | :---: | :---: | :---: | :---: |\n"
    f"| **점수(점)** | {SCORES[0]} | {SCORES[1]} | {SCORES[2]} | {SCORES[3]} |"
)

# ---------------------------------------------------------------------------
# 질문 1: 모평균 m 구하기
# ---------------------------------------------------------------------------
st.markdown("**(1) 선수 4명 전체 점수의 평균(모평균 $m$)은 몇 점인지 구해 보세요.**")

c1_in, c1_btn, _ = st.columns([1.4, 0.8, 3.0], vertical_alignment="bottom")
with c1_in:
    ans_m = st.text_input("4명 전체 평균 입력", placeholder="예: 10", label_visibility="collapsed", key="in_p1_m")
with c1_btn:
    chk_m = st.button("확인", key="btn_p1_m")

if chk_m or st.session_state["p1_step1_done"]:
    val_m = parse_float(ans_m)
    if chk_m:
        if val_m is None:
            show_feedback(False, "숫자로 입력해 주세요.")
        elif abs(val_m - POP_MEAN) < 1e-6:
            st.session_state["p1_step1_done"] = True
            show_feedback(True, "정답입니다. 네 점수의 합이 6 + 7 + 9 + 10 = 32점이므로 전체 평균은 8점입니다.")
        elif abs(val_m - 32.0) < 1e-6:
            show_feedback(False, "4명의 점수 합계(32점)를 구했습니다. 평균을 구하려면 어떻게 해야 할까요?")
        else:
            show_feedback(
                False,
                "평균을 구하려면, 네 점수를 어떻게 연산하면 될까요?",
            )
    elif st.session_state["p1_step1_done"]:
        show_feedback(True, "확인 완료: 4명 전체의 모평균 m = 8점")

# ---------------------------------------------------------------------------
# 질문 2: 크기 2인 표본 임의추출 후 표본평균 X̄ 구하기 (질문 1 정답 시 공개)
# ---------------------------------------------------------------------------
if st.session_state["p1_step1_done"]:
    st.markdown('<div class="thin-rule"></div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-heading">표본 임의추출하기</div>', unsafe_allow_html=True)
    st.markdown(
        "만약, 지금처럼 4명이 아니라, 더 많은 사람들이 있는 경우는 어떻게 평균을 구할 수 있을까요?  \n \n"
        "전체를 모두 조사하기 어려운 상황에서는 일부만 임의로 뽑아 평균을 구합니다.  \n"
        "위 4명 중에서 임의로 **2명** 을 뽑아 점수의 평균을 구하고, 원래의 평균과 비교해봅시다."
    )

    p_idx = st.session_state["p1_picked"]
    s1, s2 = SCORES[p_idx[0]], SCORES[p_idx[1]]
    target_xbar = (s1 + s2) / 2.0

    col_info, col_redraw = st.columns([3.2, 1.2], vertical_alignment="center")
    with col_info:
        st.markdown(
            f"- 뽑힌 선수: **{p_idx[0] + 1}번 선수({s1}점)**, **{p_idx[1] + 1}번 선수({s2}점)**"
        )
    with col_redraw:
        if st.button("다른 2명 뽑기", key="btn_redraw_2"):
            st.session_state["p1_picked"] = draw_two_players(exclude=p_idx)
            st.session_state["p1_step2_done"] = False
            st.rerun()

    st.markdown("**(2) 방금 뽑힌 두 선수 점수의 평균(표본평균 $\\bar{X}$)을 구해 보세요.**")
    c2_in, c2_btn, _ = st.columns([1.4, 0.8, 3.0], vertical_alignment="bottom")
    with c2_in:
        ans_xbar = st.text_input(
            "표본평균 입력", placeholder="예: 7.5", label_visibility="collapsed", key="in_p1_xbar"
        )
    with c2_btn:
        chk_xbar = st.button("확인", key="btn_p1_xbar")

    if chk_xbar:
        val_x = parse_float(ans_xbar)
        if val_x is None:
            show_feedback(False, "숫자로 입력해 주세요.")
        elif abs(val_x - target_xbar) < 1e-6:
            st.session_state["p1_step2_done"] = True
            rec = (f"{p_idx[0] + 1}번({s1}점), {p_idx[1] + 1}번({s2}점)", target_xbar)
            if not st.session_state["p1_history"] or st.session_state["p1_history"][-1] != rec:
                st.session_state["p1_history"].append(rec)
            if abs(target_xbar - POP_MEAN) < 1e-6:
                show_feedback(
                    True,
                    f"정답입니다! (X̄ = {target_xbar:g}점) 이번 표본은 모평균 m = 8점과 같게 나왔습니다.",
                )
            else:
                show_feedback(
                    True,
                    f"정답입니다(X̄ = {target_xbar:g}점). 4명 전체의 모평균 m = 8점과 조금 다른 값이 나왔습니다.",
                )
        elif abs(val_x - (s1 + s2)) < 1e-6:
            show_feedback(
                False,
                f"두 점수의 합({s1 + s2}점)을 입력했습니다. 뽑은 인원수 2로 나누어 평균을 구해 보세요.",
            )
        elif abs(val_x - POP_MEAN) < 1e-6 and abs(target_xbar - POP_MEAN) > 1e-6:
            show_feedback(
                False,
                f"8점은 4명 전체의 모평균(m)입니다. 방금 뽑힌 두 선수의 점수({s1}점, {s2}점)만의 평균을 구해 보세요.",
            )
        else:
            show_feedback(
                False,
                f"({s1} + {s2}) ÷ 2 를 다시 계산해 보세요.",
            )
    elif st.session_state["p1_step2_done"]:
        show_feedback(True, f"확인 완료: ({s1} + {s2}) ÷ 2 = {target_xbar:g}점")

# ---------------------------------------------------------------------------
# 질문 2 정답 시: 여러 번 뽑아 비교 & 개념 정리 & 다음 페이지 이동
# ---------------------------------------------------------------------------
if st.session_state["p1_step2_done"]:
    st.markdown('<div class="thin-rule"></div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-heading">여러 번 뽑아 결과 비교해 보기</div>', unsafe_allow_html=True)
    st.markdown(
        "같은 4명에서 2명을 뽑더라도 누가 뽑히느냐에 따라 표본평균 $\\bar{X}$의 값은 `6.5점`부터 `9.5점`까지 달라집니다.  \n"
        "아래 버튼을 눌러 다른 조합이 뽑힐 때 평균이 어떻게 변하는지 확인해봅시다."
    )

    if st.button("2명씩 한 번 더 뽑아 기록에 추가하기", key="btn_more_sample"):
        idx_more = draw_two_players()
        a, b = SCORES[idx_more[0]], SCORES[idx_more[1]]
        st.session_state["p1_history"].append(
            (f"{idx_more[0] + 1}번({a}점), {idx_more[1] + 1}번({b}점)", (a + b) / 2.0)
        )

    if st.session_state["p1_history"]:
        lines = [
            "| 시행 | 뽑힌 두 선수 | 표본평균 $\\bar{X}$ | 모평균 $m=8$과의 차이 |",
            "| :---: | :--- | :---: | :---: |",
        ]
        for i, (desc, xm) in enumerate(st.session_state["p1_history"][-6:], start=1):
            diff = xm - POP_MEAN
            lines.append(f"| {i} | {desc} | **{xm:g}점** | {diff:+g}점 |")
        st.markdown("\n".join(lines))

    st.markdown('<div class="thin-rule"></div>', unsafe_allow_html=True)
    st.markdown(
        "**정리**  \n"
        "모집단 전체의 평균인 **모평균** $m$은 하나로 정해진 상수(`8점`)이지만, "
        "임의추출한 표본의 평균인 **표본평균** $\\bar{X}$는 뽑힌 표본에 따라 다른 값을 가질 수 있는 **확률변수**입니다. "
        "그렇다면 표본평균 $\\bar{X}$들을 아주 많이 모으면 어떤 분포를 이룰까요?"
    )
    st.markdown('<div class="thin-rule"></div>', unsafe_allow_html=True)

    if st.button("다음 단계로 이동: 2. 표본평균의 분포 →", type="primary", key="go_page2"):
        st.switch_page("pages/2_표본평균의_분포.py")
