from __future__ import annotations

import streamlit as st


def apply_base_style() -> None:
    """컴퓨터의 라이트/다크 설정(prefers-color-scheme)에 맞춰 배경색과 글자색 대비를 명확히 고정합니다."""
    st.markdown(
        """
        <style>
        @import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard/dist/web/static/pretendard.css');

        html, body, [class*="css"] {
            font-family: 'Pretendard', -apple-system, BlinkMacSystemFont, system-ui, sans-serif;
            font-size: 16px;
            line-height: 1.65;
        }

        .block-container {
            max-width: 54rem;
            padding-top: 2rem;
            padding-bottom: 3.5rem;
        }

        h1, h2, h3, p, li, label, td, th {
            word-break: keep-all;
        }

        /* ── 기본 (라이트 모드) ── */
        .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stHeader"] {
            background-color: #FFFFFF !important;
            color: #18181B !important;
        }
        [data-testid="stSidebar"] {
            background-color: #F4F4F5 !important;
            border-right: 1px solid #E4E4E7;
        }
        .stMarkdown p,
        .stMarkdown li,
        [data-testid="stRadio"] label p,
        [data-testid="stRadio"] label span,
        [data-testid="stRadio"] div[data-testid="stMarkdownContainer"] p,
        [data-testid="stCheckbox"] label p,
        [data-testid="stSidebarNav"] span,
        [data-testid="stSidebarNav"] a,
        [data-testid="stWidgetLabel"] p {
            color: #18181B !important;
            opacity: 1 !important;
        }
        code {
            background-color: #F4F4F5 !important;
            color: #18181B !important;
        }

        .lesson-title {
            font-size: 1.55rem;
            font-weight: 700;
            letter-spacing: -0.02em;
            color: #18181B !important;
            margin: 0 0 0.3rem 0;
        }
        .lesson-goal {
            font-size: 0.95rem;
            color: #52525B !important;
            margin: 0 0 1.25rem 0;
            padding-bottom: 0.9rem;
            border-bottom: 1px solid #E4E4E7;
        }
        .sub-heading {
            font-size: 1.12rem;
            font-weight: 700;
            color: #18181B !important;
            margin: 1.6rem 0 0.5rem 0;
        }
        .thin-rule {
            border-top: 1px solid #E4E4E7;
            margin: 1.75rem 0;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            margin: 0.6rem 0 1rem 0;
            font-variant-numeric: tabular-nums;
        }
        th {
            background-color: #F4F4F5 !important;
            color: #18181B !important;
            font-weight: 600 !important;
            font-size: 0.92rem;
            padding: 0.5rem 0.6rem !important;
            border-top: 1px solid #D4D4D8 !important;
            border-bottom: 1px solid #D4D4D8 !important;
            text-align: center !important;
        }
        td {
            color: #18181B !important;
            padding: 0.5rem 0.6rem !important;
            border-bottom: 1px solid #E4E4E7 !important;
            text-align: center !important;
            font-size: 0.95rem;
        }

        .fb-ok {
            color: #15803D !important;
            font-size: 0.94rem;
            font-weight: 600;
            margin: 0.35rem 0 0.75rem 0;
        }
        .fb-hint {
            color: #B91C1C !important;
            font-size: 0.94rem;
            font-weight: 600;
            margin: 0.35rem 0 0.75rem 0;
        }

        .summary-note {
            border-top: 1.5px solid #27272A;
            border-bottom: 1px solid #D4D4D8;
            padding: 0.9rem 0.2rem;
            margin: 1.1rem 0;
            color: #18181B !important;
        }

        .stButton > button,
        .stFormSubmitButton > button {
            min-height: 40px;
            border-radius: 6px;
            font-weight: 600;
            font-size: 0.92rem;
            background-color: #FFFFFF !important;
            color: #18181B !important;
            border: 1px solid #D4D4D8 !important;
        }
        .stButton > button[kind="primary"],
        .stFormSubmitButton > button[kind="primary"] {
            background-color: #18181B !important;
            border-color: #18181B !important;
            color: #FFFFFF !important;
        }

        /* ── 다크 모드 (컴퓨터 OS 다크 모드일 때) ── */
        @media (prefers-color-scheme: dark) {
            .stApp,
            [data-testid="stAppViewContainer"],
            [data-testid="stHeader"] {
                background-color: #0E1117 !important;
                color: #F4F4F5 !important;
            }
            [data-testid="stSidebar"] {
                background-color: #18181B !important;
                border-right: 1px solid #27272A;
            }
            .stMarkdown p,
            .stMarkdown li,
            [data-testid="stRadio"] label p,
            [data-testid="stRadio"] label span,
            [data-testid="stRadio"] div[data-testid="stMarkdownContainer"] p,
            [data-testid="stCheckbox"] label p,
            [data-testid="stSidebarNav"] span,
            [data-testid="stSidebarNav"] a,
            [data-testid="stWidgetLabel"] p {
                color: #F4F4F5 !important;
                opacity: 1 !important;
            }
            code {
                background-color: #27272A !important;
                color: #F4F4F5 !important;
            }
            .lesson-title {
                color: #F4F4F5 !important;
            }
            .lesson-goal {
                color: #A1A1AA !important;
                border-bottom-color: #27272A;
            }
            .sub-heading {
                color: #F4F4F5 !important;
            }
            .thin-rule {
                border-top-color: #27272A;
            }
            th {
                background-color: #18181B !important;
                color: #F4F4F5 !important;
                border-top-color: #3F3F46 !important;
                border-bottom-color: #3F3F46 !important;
            }
            td {
                color: #F4F4F5 !important;
                border-bottom-color: #27272A !important;
            }
            .fb-ok {
                color: #4ADE80 !important;
            }
            .fb-hint {
                color: #F87171 !important;
            }
            .summary-note {
                border-top-color: #A1A1AA;
                border-bottom-color: #3F3F46;
                color: #F4F4F5 !important;
            }
            .stButton > button,
            .stFormSubmitButton > button {
                background-color: #18181B !important;
                color: #F4F4F5 !important;
                border-color: #3F3F46 !important;
            }
            .stButton > button[kind="primary"],
            .stFormSubmitButton > button[kind="primary"] {
                background-color: #F4F4F5 !important;
                border-color: #F4F4F5 !important;
                color: #09090B !important;
            }
        }

        iframe {
            border: none !important;
            display: block;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_header(title: str, goal: str) -> None:
    apply_base_style()
    st.markdown(
        f'<h1 class="lesson-title">{title}</h1>'
        f'<p class="lesson-goal">{goal}</p>',
        unsafe_allow_html=True,
    )


def show_feedback(ok: bool, text: str) -> None:
    if ok:
        st.success(text)
    else:
        st.warning(text)
