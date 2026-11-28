from __future__ import annotations

import streamlit as st

from ui_common import render_header, show_feedback

render_header(
    "4. 형성평가 및 마무리",
    "오늘 배운 핵심 개념을 한 문제씩 차례대로 확인하고 수업을 마무리합니다.",
)

QUESTIONS = [
    {
        "title": "모평균과 표본평균",
        "prompt": "모평균 $m$과 표본평균 $\\bar{X}$에 대한 설명으로 옳은 것은?",
        "options": [
            "모평균 m은 고정된 상수이고, 표본평균 X̄는 뽑는 표본에 따라 달라지는 확률변수이다.",
            "표본평균 X̄는 언제나 모평균 m과 완전히 같은 값이 나온다.",
            "모평균 m은 표본을 뽑을 때마다 값이 계속 바뀐다.",
        ],
        "answer_idx": 0,
        "ok_msg": "정답입니다. 모평균 m은 하나로 정해진 상수이고, 표본평균 X̄는 추출한 표본에 따라 값이 달라지는 확률변수입니다.",
        "hints": {
            1: "1단계에서 2명씩 뽑을 때마다 평균이 항상 같았는지 떠올려 보세요.",
            2: "모평균 m은 모집단 전체의 평균입니다. 표본에 따라 값이 바뀔까요?",
        },
    },
    {
        "title": "표본 크기 n과 분포의 변화",
        "prompt": "표본의 크기 $n$을 크게 할수록 표본평균 $\\bar{X}$의 분포는 어떻게 변할까요?",
        "options": [
            "중심은 모평균 m으로 같고, 자료가 m 주변에 더 촘촘하게 모인다(표준편차가 작아진다).",
            "중심인 모평균 m의 위치가 오른쪽으로 점점 커진다.",
            "모집단이 정규분포가 아니면 n이 커져도 절대 종 모양이 되지 않는다.",
        ],
        "answer_idx": 0,
        "ok_msg": "정답입니다. n이 커질수록 표준편차가 σ/√n으로 줄어들어 m 주변에 촘촘히 모이고, 비정규 모집단도 종 모양(정규분포)에 가까워집니다.",
        "hints": {
            1: "막대의 세로 높이 말고, 가로축의 중심 위치를 살펴보세요.",
            2: "2단계 시뮬레이터에서 n을 30 이상으로 키웠을 때의 모양을 떠올려 보세요.",
        },
    },
    {
        "title": "신뢰도 95%의 의미",
        "prompt": "'모평균 $m$에 대한 신뢰도 95%의 신뢰구간'이 뜻하는 바로 옳은 것은?",
        "options": [
            "표본을 뽑아 신뢰구간을 만드는 일을 100번 반복하면, 그중 약 95개의 구간이 진짜 모평균 m을 포함한다.",
            "뽑은 100명의 자료 중 95명의 값이 반드시 이 구간 안에 들어간다.",
            "신뢰도를 100%로 만들면 구간이 매우 좁아져서 가장 유용한 통계가 된다.",
        ],
        "answer_idx": 0,
        "ok_msg": "정답입니다. 신뢰도 95%는 반복해서 만든 신뢰구간들 중 약 95%가 모평균 m을 포함한다는 뜻입니다.",
        "hints": {
            1: "신뢰구간이 포함하려는 대상이 '개별 자료값'인지 '모평균 m'인지 생각해 보세요.",
            2: "3단계에서 본 '눈·비 올 확률 0% ~ 100%' 사진을 떠올려 보세요.",
        },
    },
    {
        "title": "신뢰구간의 길이",
        "prompt": "모평균을 더 정밀하게 추정하기 위해 신뢰구간의 길이를 더 **짧게** 만들고 싶을 때 옳은 방법은?",
        "options": [
            "표본의 크기 n을 더 크게 늘린다.",
            "신뢰도를 95%에서 99%로 높인다.",
            "표본평균 x̄의 값을 더 작게 잡는다.",
        ],
        "answer_idx": 0,
        "ok_msg": "정답입니다. 표본의 크기 n을 늘리면 분모 √n이 커지므로 같은 신뢰도에서도 구간이 짧아져 더 정밀해집니다.",
        "hints": {
            1: "신뢰도를 높이면 팔을 더 넓게 벌리는지, 좁게 벌리는지 생각해 보세요.",
            2: "표본평균 x̄는 구간의 중심 위치와 길이 중 무엇을 결정할까요?",
        },
    },
]

if "p4_step" not in st.session_state:
    st.session_state["p4_step"] = 0
if "p4_solved" not in st.session_state:
    st.session_state["p4_solved"] = False

step = st.session_state["p4_step"]
total = len(QUESTIONS)

# 상단 진행률 바
progress_val = min(1.0, (step + (1 if st.session_state["p4_solved"] else 0)) / total)
st.progress(progress_val, text=f"진행 상황: {min(step + 1, total)} / {total}단계" if step < total else "모든 문항 완료 (4 / 4)")

if step < total:
    q = QUESTIONS[step]

    with st.container(border=True):
        st.caption(f"문제 {step + 1} · {q['title']}")
        st.markdown(f"#### {q['prompt']}")

        choice = st.radio(
            f"문제 {step + 1} 보기",
            q["options"],
            index=None,
            label_visibility="collapsed",
            key=f"p4_radio_{step}",
        )

        col_chk, col_next, _ = st.columns([1.0, 1.4, 3.0], vertical_alignment="center")
        with col_chk:
            clicked_chk = st.button("정답 확인", key=f"p4_check_{step}")

        if clicked_chk:
            if choice is None:
                show_feedback(False, "보기를 하나 선택한 뒤 확인을 눌러 주세요.")
            else:
                chosen_idx = q["options"].index(choice)
                if chosen_idx == q["answer_idx"]:
                    st.session_state["p4_solved"] = True
                else:
                    st.session_state["p4_solved"] = False
                    show_feedback(False, q["hints"][chosen_idx])

        if st.session_state["p4_solved"]:
            show_feedback(True, q["ok_msg"])
            next_label = "다음 문제 →" if step + 1 < total else "수업 마무리 보기 →"
            with col_next:
                if st.button(next_label, type="primary", key=f"p4_next_{step}"):
                    st.session_state["p4_step"] += 1
                    st.session_state["p4_solved"] = False
                    st.rerun()
else:
    st.success("네 개의 확인 문제를 모두 해결했습니다. 오늘 배운 핵심 내용을 정리하며 수업을 마무리합니다.")

    c1, c2, c3 = st.columns(3, gap="medium")
    with c1:
        with st.container(border=True):
            st.markdown("**1. 모평균과 표본평균**")
            st.latex(r"\bar{X} = \frac{1}{n}(X_1 + \cdots + X_n)")
            st.markdown(
                "모평균 $m$은 하나로 정해진 상수이고, "
                "표본평균 $\\bar{X}$는 뽑힌 표본에 따라 값이 달라지는 **확률변수**입니다."
            )

    with c2:
        with st.container(border=True):
            st.markdown("**2. 표본평균의 분포**")
            st.latex(r"E(\bar{X})=m,\;\; \sigma(\bar{X})=\frac{\sigma}{\sqrt{n}}")
            st.markdown(
                "표본 크기 $n$이 충분히 크면 모집단 분포와 관계없이 "
                "$\\bar{X}$는 근사적으로 정규분포 $N\\!\\left(m, \\frac{\\sigma^2}{n}\\right)$을 따릅니다."
            )

    with c3:
        with st.container(border=True):
            st.markdown("**3. 신뢰구간과 길이**")
            st.latex(r"L = 2k\frac{\sigma}{\sqrt{n}}")
            st.markdown(
                "신뢰도를 높이면 구간의 길이가 **길어지고**, "
                "표본의 크기 $n$을 크게 하면 구간의 길이가 **짧아져** 더 정밀해집니다."
            )

    st.markdown("")
    if st.button("형성평가 처음부터 다시 풀기", key="p4_restart"):
        st.session_state["p4_step"] = 0
        st.session_state["p4_solved"] = False
        st.rerun()
