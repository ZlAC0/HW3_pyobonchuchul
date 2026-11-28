from __future__ import annotations

import textwrap
from typing import Optional

import streamlit as st
import streamlit.components.v1 as components

from ui_common import render_header, show_feedback

render_header(
    "3. 모평균의 추정과 신뢰구간",
    "표본평균 하나로 알 수 없는 모평균 m을 어떻게 추정하는지 이해하고, 신뢰구간의 의미와 길이를 탐구합니다.",
)


def parse_float(raw: str) -> Optional[float]:
    s = raw.strip().replace("봉지", "").replace("개", "").replace("g", "").replace(" ", "")
    if not s:
        return None
    try:
        return float(s)
    except ValueError:
        return None


def build_ci_canvas_html() -> str:
    return textwrap.dedent(
        """
        <!DOCTYPE html>
        <html lang="ko">
        <head>
        <meta charset="UTF-8" />
        <style>
          @import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard/dist/web/static/pretendard.css');
          * { box-sizing: border-box; }
          :root {
            --fg: #18181B;
            --muted: #52525B;
            --border: #D4D4D8;
            --ctrl-bg: #FFFFFF;
            --active-bg: #18181B;
            --active-fg: #FFFFFF;
          }
          body[data-theme="dark"] {
            --fg: #F4F4F5;
            --muted: #A1A1AA;
            --border: #3F3F46;
            --ctrl-bg: #18181B;
            --active-bg: #F4F4F5;
            --active-fg: #09090B;
          }
          html, body {
            margin: 0;
            padding: 0;
            background: transparent;
            color: var(--fg);
            font-family: 'Pretendard', -apple-system, BlinkMacSystemFont, sans-serif;
            font-size: 14px;
            user-select: none;
          }
          .toolbar {
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            justify-content: space-between;
            gap: 10px 16px;
            padding: 6px 0 12px 0;
            border-bottom: 1px solid var(--border);
          }
          .group {
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            gap: 6px;
          }
          .lbl {
            font-size: 13px;
            font-weight: 600;
            color: var(--muted);
            margin-right: 2px;
          }
          button {
            height: 36px;
            border: 1px solid var(--border);
            border-radius: 6px;
            background: var(--ctrl-bg);
            color: var(--fg);
            font-family: inherit;
            font-size: 13px;
            font-weight: 600;
            padding: 0 10px;
            cursor: pointer;
          }
          button:hover { border-color: var(--fg); }
          button.seg-active, button.primary {
            background: var(--active-bg);
            border-color: var(--active-bg);
            color: var(--active-fg);
          }
          canvas {
            display: block;
            width: 100%;
            height: 420px;
          }
        </style>
        </head>
        <body>
        <div class="toolbar">
          <div class="group" id="confBtns">
            <span class="lbl">신뢰도</span>
            <button type="button" data-k="1.96" data-lbl="95%" class="seg-active">95% (k = 1.96)</button>
            <button type="button" data-k="2.58" data-lbl="99%">99% (k = 2.58)</button>
          </div>

          <div class="group" id="nBtns">
            <span class="lbl">표본 크기 n</span>
            <button type="button" data-n="9">9</button>
            <button type="button" data-n="16" class="seg-active">16</button>
            <button type="button" data-n="36">36</button>
            <button type="button" data-n="64">64</button>
          </div>

          <div class="group" id="cntBtns">
            <span class="lbl">추출 횟수</span>
            <button type="button" data-cnt="20" class="seg-active">20번</button>
            <button type="button" data-cnt="100">100번</button>
            <button type="button" data-cnt="1000">1,000번</button>
          </div>

          <div class="group">
            <button id="btnResample" type="button" class="primary">새로 추출</button>
          </div>
        </div>

        <canvas id="ciCv"></canvas>

        <script>
        (function() {
          const cv = document.getElementById('ciCv');
          const ctx = cv.getContext('2d');

          const PALETTES = {
            light: {
              text: '#18181B',
              muted: '#52525B',
              axis: '#A1A1AA',
              hitLine: '#2563EB',
              hitDot: '#1D4ED8',
              miss: '#DC2626',
              lenHighlight: '#1D4ED8',
            },
            dark: {
              text: '#F4F4F5',
              muted: '#A1A1AA',
              axis: '#52525B',
              hitLine: '#60A5FA',
              hitDot: '#38BDF8',
              miss: '#F87171',
              lenHighlight: '#38BDF8',
            }
          };

          function detectDark() {
            try {
              const parentApp = window.parent && window.parent.document.querySelector('[data-testid="stAppViewContainer"]');
              if (parentApp) {
                const bg = window.parent.getComputedStyle(parentApp).backgroundColor;
                const m = bg && bg.match(/\\d+/g);
                if (m && m.length >= 3) {
                  const lum = 0.299 * (+m[0]) + 0.587 * (+m[1]) + 0.114 * (+m[2]);
                  return lum < 128;
                }
              }
            } catch (e) {}
            return !!(window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches);
          }

          function syncTheme() {
            const dark = detectDark();
            document.body.setAttribute('data-theme', dark ? 'dark' : 'light');
            return PALETTES[dark ? 'dark' : 'light'];
          }

          const M = 50.0;
          const SIGMA = 12.0;

          let countVal = 20;
          let kVal = 1.96;
          let confLabel = '95%';
          let nVal = 16;
          let zSamples = [];

          const H = 420;
          let W = 820;

          function randn() {
            let u = 0, v = 0;
            while (u === 0) u = Math.random();
            while (v === 0) v = Math.random();
            return Math.sqrt(-2.0 * Math.log(u)) * Math.cos(2.0 * Math.PI * v);
          }

          function drawNewSamples() {
            zSamples = [];
            for (let i = 0; i < countVal; i++) zSamples.push(randn());
            render();
          }

          function xPx(val, plotL, plotW) {
            return plotL + ((val - 32.0) / 36.0) * plotW;
          }

          function render() {
            const P = syncTheme();
            ctx.clearRect(0, 0, W, H);
            const sideW = W < 640 ? 0 : 230;
            const plotL = 16;
            const plotR = W - sideW - (sideW > 0 ? 20 : 16);
            const plotW = Math.max(240, plotR - plotL);
            const infoX = plotR + 18;

            const se = SIGMA / Math.sqrt(nVal);
            const half = kVal * se;
            const length = 2 * half;

            ctx.fillStyle = P.text;
            ctx.font = '600 13px Pretendard, sans-serif';
            ctx.textAlign = 'left';
            ctx.fillText(
              '표본 추출을 ' + countVal.toLocaleString() + '번 반복해 만든 신뢰구간 (모평균 m = 50, σ = 12)',
              plotL,
              24
            );

            let hitCount = 0;
            const topY = 44;
            const spanY = 312;
            const rowGap = countVal <= 20 ? 15.5 : (spanY / countVal);
            const hits = [];
            const misses = [];

            for (let i = 0; i < countVal; i++) {
              const xbar = M + zSamples[i] * se;
              const lo = xbar - half;
              const hi = xbar + half;
              const contains = (lo <= M && M <= hi);
              if (contains) {
                hitCount += 1;
                hits.push({ i, lo, hi, xbar });
              } else {
                misses.push({ i, lo, hi, xbar });
              }
            }

            // 1) m을 포함한 파란 선분 먼저 그리기
            ctx.save();
            ctx.strokeStyle = P.hitLine;
            ctx.fillStyle = P.hitDot;
            ctx.lineWidth = countVal === 20 ? 1.8 : (countVal === 100 ? 1.2 : 0.9);
            ctx.globalAlpha = countVal === 1000 ? 0.28 : (countVal === 100 ? 0.72 : 1.0);
            for (const it of hits) {
              const y = topY + it.i * rowGap;
              const px1 = xPx(it.lo, plotL, plotW);
              const px2 = xPx(it.hi, plotL, plotW);
              const pxM = xPx(it.xbar, plotL, plotW);
              ctx.beginPath();
              ctx.moveTo(px1, y);
              ctx.lineTo(px2, y);
              ctx.stroke();
              if (countVal === 20) {
                ctx.beginPath();
                ctx.moveTo(px1, y - 3);
                ctx.lineTo(px1, y + 3);
                ctx.moveTo(px2, y - 3);
                ctx.lineTo(px2, y + 3);
                ctx.stroke();
                ctx.beginPath();
                ctx.arc(pxM, y, 2.8, 0, Math.PI * 2);
                ctx.fill();
              } else if (countVal === 100) {
                ctx.beginPath();
                ctx.arc(pxM, y, 1.5, 0, Math.PI * 2);
                ctx.fill();
              }
            }
            ctx.restore();

            // 2) m을 벗어난 빨간 선분을 위에 겹쳐서 선명히 표시
            ctx.save();
            ctx.strokeStyle = P.miss;
            ctx.fillStyle = P.miss;
            ctx.lineWidth = countVal === 20 ? 2.2 : 1.8;
            for (const it of misses) {
              const y = topY + it.i * rowGap;
              const px1 = xPx(it.lo, plotL, plotW);
              const px2 = xPx(it.hi, plotL, plotW);
              const pxM = xPx(it.xbar, plotL, plotW);
              ctx.beginPath();
              ctx.moveTo(px1, y);
              ctx.lineTo(px2, y);
              ctx.stroke();
              if (countVal <= 100) {
                ctx.beginPath();
                ctx.moveTo(px1, y - 2.5);
                ctx.lineTo(px1, y + 2.5);
                ctx.moveTo(px2, y - 2.5);
                ctx.lineTo(px2, y + 2.5);
                ctx.stroke();
                ctx.beginPath();
                ctx.arc(pxM, y, countVal === 20 ? 2.8 : 1.8, 0, Math.PI * 2);
                ctx.fill();
              } else {
                ctx.beginPath();
                ctx.arc(pxM, y, 2.0, 0, Math.PI * 2);
                ctx.fill();
              }
            }
            ctx.restore();

            // 모평균 m = 50 세로 기준선
            const mLineX = xPx(M, plotL, plotW);
            ctx.save();
            ctx.strokeStyle = P.miss;
            ctx.lineWidth = 1.6;
            ctx.setLineDash([4, 4]);
            ctx.beginPath();
            ctx.moveTo(mLineX, 34);
            ctx.lineTo(mLineX, 362);
            ctx.stroke();
            ctx.setLineDash([]);
            ctx.fillStyle = P.miss;
            ctx.font = '600 12px Pretendard, sans-serif';
            ctx.textAlign = 'center';
            ctx.fillText('모평균 m = 50', mLineX, 406);
            ctx.restore();

            const axisY = 366;
            ctx.strokeStyle = P.axis;
            ctx.lineWidth = 1;
            ctx.beginPath();
            ctx.moveTo(plotL, axisY);
            ctx.lineTo(plotR, axisY);
            ctx.stroke();

            ctx.fillStyle = P.muted;
            ctx.font = '500 12px Pretendard, sans-serif';
            ctx.textAlign = 'center';
            for (let v = 35; v <= 65; v += 5) {
              const px = xPx(v, plotL, plotW);
              ctx.beginPath();
              ctx.moveTo(px, axisY);
              ctx.lineTo(px, axisY + 5);
              ctx.stroke();
              ctx.fillText(String(v), px, axisY + 18);
            }

            if (sideW > 0) {
              const pct = ((hitCount / countVal) * 100).toFixed(1);
              const rows = [
                ['신뢰도', confLabel],
                ['표본 크기 n', String(nVal)],
                ['한 구간의 길이 L', length.toFixed(2)],
                ['m 포함 구간', hitCount.toLocaleString() + ' / ' + countVal.toLocaleString() + ' (' + pct + '%)'],
                ['m 벗어난 구간', (countVal - hitCount).toLocaleString() + '개'],
              ];
              let cy = 54;
              for (const [k, v] of rows) {
                ctx.fillStyle = P.muted;
                ctx.font = '500 12.5px Pretendard, sans-serif';
                ctx.textAlign = 'left';
                ctx.fillText(k, infoX, cy);

                ctx.fillStyle = k === '한 구간의 길이 L' ? P.lenHighlight : P.text;
                ctx.font = '700 13.5px Pretendard, sans-serif';
                ctx.textAlign = 'right';
                ctx.fillText(v, W - 8, cy);
                cy += 28;
              }

              ctx.fillStyle = P.muted;
              ctx.font = '400 12px Pretendard, sans-serif';
              ctx.textAlign = 'left';
              ctx.fillText('가운데 점: 각 표본의 평균 x̄', infoX, cy + 14);
              ctx.fillStyle = P.hitLine;
              ctx.fillText('파란 선분: m을 포함한 구간', infoX, cy + 34);
              ctx.fillStyle = P.miss;
              ctx.fillText('빨간 선분: m을 벗어난 구간', infoX, cy + 54);
            }
          }

          document.querySelectorAll('#confBtns button').forEach((btn) => {
            btn.addEventListener('click', () => {
              document.querySelectorAll('#confBtns button').forEach((b) => b.classList.remove('seg-active'));
              btn.classList.add('seg-active');
              kVal = parseFloat(btn.getAttribute('data-k'));
              confLabel = btn.getAttribute('data-lbl');
              render();
            });
          });

          document.querySelectorAll('#nBtns button').forEach((btn) => {
            btn.addEventListener('click', () => {
              document.querySelectorAll('#nBtns button').forEach((b) => b.classList.remove('seg-active'));
              btn.classList.add('seg-active');
              nVal = parseInt(btn.getAttribute('data-n'), 10);
              render();
            });
          });

          document.querySelectorAll('#cntBtns button').forEach((btn) => {
            btn.addEventListener('click', () => {
              document.querySelectorAll('#cntBtns button').forEach((b) => b.classList.remove('seg-active'));
              btn.classList.add('seg-active');
              countVal = parseInt(btn.getAttribute('data-cnt'), 10);
              drawNewSamples();
            });
          });

          document.getElementById('btnResample').addEventListener('click', drawNewSamples);

          if (window.matchMedia) {
            window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', render);
          }
          try {
            if (window.parent && window.parent.document) {
              new MutationObserver(render).observe(
                window.parent.document.documentElement,
                { attributes: true, subtree: true, attributeFilter: ['style', 'class'] }
              );
            }
          } catch (e) {}

          function resize() {
            const w = Math.max(320, document.body.clientWidth || 820);
            const dpr = Math.min(window.devicePixelRatio || 1, 2.5);
            W = w;
            cv.width = Math.round(w * dpr);
            cv.height = Math.round(H * dpr);
            ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
            render();
          }
          if (typeof ResizeObserver !== 'undefined') {
            new ResizeObserver(resize).observe(document.body);
          } else {
            window.addEventListener('resize', resize);
          }

          drawNewSamples();
          resize();
        })();
        </script>
        </body>
        </html>
        """
    )


if "p3_q1_done" not in st.session_state:
    st.session_state["p3_q1_done"] = False
if "p3_q2_done" not in st.session_state:
    st.session_state["p3_q2_done"] = False

# ---------------------------------------------------------------------------
# 1. 도입: 이 표본평균이 진짜 평균이랑 얼마나 비슷할까? -> 신뢰구간과 팔 벌리는 길이
# ---------------------------------------------------------------------------
st.markdown('<div class="sub-heading">생각 열기 · 내가 구한 평균이 진짜 평균이랑 얼마나 비슷할까?</div>', unsafe_allow_html=True)
st.markdown(
    "어느 과자 공장에서 생산되는 과자 전체의 평균 무게(모평균 $m$)를 알아보려고 합니다.  \n"
    "모든 과자 봉지를 다 뜯어볼 수는 없어 임의로 **25봉지($n = 25$)** 만 뽑아 무게를 재었더니 평균이 **$\\bar{x} = 60\\text{g}$** 이었습니다.  \n"
    "포장 기계의 모표준편차는 $\\sigma = 5\\text{g}$으로 알려져 있습니다."
)
st.markdown(
    "그렇다면, **내가 뽑아 구한 $60\\text{g}$이 진짜 모평균 $m$과 얼마나 비슷할까요?** \n\n"
    "임의추출 때마다 평균은 조금씩 달라지므로, $60\\text{g}$ 하나만 딱 찍어서 말하면 실제와는 조금 다를 수 있습니다.  \n"
    "그래서 우리는 $\\bar{x} = 60\\text{g}$을 중심으로 양쪽으로 팔을 벌려 **\"진짜 모평균 $m$은 이 구간 안에 있을 것이다\"** 라고 범위를 잡습니다.  \n이것이 **신뢰구간**입니다."
)

# ---------------------------------------------------------------------------
# 2. 팔 벌리는 길이와 신뢰도, 그리고 '100% 신뢰구간'의 함정
# ---------------------------------------------------------------------------
st.markdown('<div class="thin-rule"></div>', unsafe_allow_html=True)
st.markdown('<div class="sub-heading">팔을 벌리는 길이와 신뢰도: 무조건 100%가 좋은 걸까?</div>', unsafe_allow_html=True)
st.markdown(
    "이전 단계에서 표본평균 $\\bar{X}$는 평균이 $m$, 표준편차가 $\\dfrac{\\sigma}{\\sqrt{n}}$인 정규분포를 따른다는 것을 확인했습니다.  \n"
    "이때 신뢰도는 표본평균의 평균 $\\bar{x}$의 양옆으로  **어느정도의 오차범위 안에 모평균 $m$이 있을지** 를 확인하는 수단입니다.\n"
    "- 양옆으로 $1.96 \\times \\dfrac{\\sigma}{\\sqrt{n}}$만큼 팔을 벌리면 **신뢰도 95%의 신뢰구간**\n"
    "- 양옆으로 $2.58 \\times \\dfrac{\\sigma}{\\sqrt{n}}$만큼 팔을 더 넓게 벌리면 **신뢰도 99%의 신뢰구간**"
)

st.markdown(
    "| 신뢰도 | 모평균 $m$에 대한 신뢰구간 | 신뢰구간의 길이 $L$ (팔을 벌린 전체 폭) |\n"
    "| :---: | :---: | :---: |\n"
    "| **95%** | $\\bar{x} - 1.96\\dfrac{\\sigma}{\\sqrt{n}} \\le m \\le \\bar{x} + 1.96\\dfrac{\\sigma}{\\sqrt{n}}$ | $2 \\times 1.96\\dfrac{\\sigma}{\\sqrt{n}}$ |\n"
    "| **99%** | $\\bar{x} - 2.58\\dfrac{\\sigma}{\\sqrt{n}} \\le m \\le \\bar{x} + 2.58\\dfrac{\\sigma}{\\sqrt{n}}$ | $2 \\times 2.58\\dfrac{\\sigma}{\\sqrt{n}}$ |"
)

st.markdown("**생각해 보기 · 신뢰도가 100%이면 좋은 자료일까요?**")
ans_100 = st.radio(
    "신뢰도가 100%이면 좋은 자료일까요?",
    ["그렇다", "아니다"],
    index=None,
    horizontal=True,
    label_visibility="collapsed",
    key="p3_quiz_100",
)

if ans_100 is None:
    st.stop()

import os
_img_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "weather_100_ci.jpg")
if os.path.exists(_img_path):
    col_img, col_cap = st.columns([1.3, 1.7], vertical_alignment="center")
    with col_img:
        st.image(_img_path, caption="틀릴 일은 없겠지만, 그닥 쓸모가 없는 정보겠죠?")
    with col_cap:
        st.markdown(
            "모평균 $m$을 무조건 포함하려고 **100% 신뢰구간**을 만들면,  \n"
            "왼쪽 사진처럼 **무조건 맞는 정보** 를 보여주게 됩니다.\n\n"
            "틀릴 일은 없지만, 정작 우산을 챙길지 말지의 정보는 주지 못하는  \n의미없는 정보죠.  \n"
            "그래서 통계에서는 적절한 신뢰도 **(95% 또는 99%)** 를 유지하면서  \n **표본의 크기 $n$을 키워** 구간의 길이를 좁힙니다."
        )

st.markdown(
    "**'신뢰도 95%'의 정확한 의미:** 모평균 $m$은 고정된 상수이고, 표본을 뽑을 때마다 $\\bar{x}$가 달라지므로 신뢰구간의 위치도 매번 바뀝니다. "
    "즉, 표본 추출을 100번 반복해 신뢰구간을 만들면 **그중 약 95개의 구간이 진짜 모평균 $m$을 포함하고 약 5개는 $m$을 벗어날 수 있다**는 뜻입니다."
)

# ---------------------------------------------------------------------------
# 3. 인터랙티브 실험: 신뢰구간의 의미와 '신뢰구간의 길이' 변화 관찰
# ---------------------------------------------------------------------------
st.markdown('<div class="thin-rule"></div>', unsafe_allow_html=True)
st.markdown('<div class="sub-heading">실험으로 확인하기 · 신뢰구간의 의미와 길이 변화</div>', unsafe_allow_html=True)
st.markdown(
    "**신뢰구간의 길이($L$)** 는 추측이 얼마나 정확한지를 나타냅니다. 구간이 너무 넓으면 추측이 막연해지고, 구간이 좁을수록 모평균을 촘촘하게 짚어낸 것입니다. "
    "아래에서 **추출 횟수(`20번` / `100번` / `1,000번`)**, **신뢰도(`95%` / `99%`)**, **표본 크기 $n$** 을 바꾸어 보며 확인해 봅시다. \n"
    "1. **신뢰도를 `95%`에서 `99%`로 높이면**: $m$을 놓치지 않으려고 팔을 더 넓게 벌리므로 길이 $L$이 **길어집니다**. (`1,000번`으로 늘리면 $m$을 벗어나는 빨간 구간이 약 50개에서 약 10개로 줄어드는 것을 확인할 수 있습니다.)\n"
    "2. **표본 크기 $n$을 `9 → 16 → 36 → 64`로 키우면**: 표본평균들이 $m$ 근처에 촘촘히 모여 분모 $\\sqrt{n}$이 커지므로, 같은 신뢰도에서도 길이 $L$이 **짧아집니다**."
)

components.html(build_ci_canvas_html(), height=510, scrolling=False)

# ---------------------------------------------------------------------------
# 4. 확인 문제 (도입의 과자 예제 숫자로 계산)
# ---------------------------------------------------------------------------
st.markdown('<div class="thin-rule"></div>', unsafe_allow_html=True)
st.markdown('<div class="sub-heading">확인 문제 · 과자 무게의 신뢰구간 길이 구하기</div>', unsafe_allow_html=True)
st.markdown(
    "앞서 살펴본 과자 공장으로 돌아가 봅시다. 모표준편차 $\\sigma = 5\\text{g}$인 과자 중에서 "
    "**$25$봉지($n = 25$)** 를 임의추출했더니 표본평균이 **$\\bar{x} = 60\\text{g}$** 이었습니다. *(단, $P(|Z| \\le 1.96) = 0.95$)*"
) 

st.markdown("**(1) 과자 전체 평균 무게 $m$에 대한 신뢰도 95% 신뢰구간의 길이($L$)는 몇 $\\text{g}$인가요?**")
c1_in, c1_btn, _ = st.columns([1.5, 0.8, 2.8], vertical_alignment="bottom")
with c1_in:
    ans_len = st.text_input("신뢰구간 길이 입력", placeholder="예: 5", label_visibility="collapsed", key="in_p3_len")
with c1_btn:
    chk_len = st.button("확인", key="btn_p3_len")

if chk_len:
    v_len = parse_float(ans_len)
    if v_len is None:
        show_feedback(False, "숫자로 입력해 주세요.")
    elif abs(v_len - 3.92) < 1e-4:
        st.session_state["p3_q1_done"] = True
        show_feedback(
            True,
            "정답입니다. σ/√n = 5/√25 = 1이므로 95% 신뢰구간은 60 - 1.96 ≤ m ≤ 60 + 1.96(58.04 ~ 61.96)이고, 구간의 길이는 2 × 1.96 = 3.92(g)입니다.",
        )
    elif abs(v_len - 1.96) < 1e-4:
        show_feedback(
            False,
            "한쪽 팔 길이만 계산했습니다. 신뢰구간은 표본평균의 양쪽으로 펼쳐진다는 점을 떠올려 보세요.",
        )
    elif abs(v_len - 0.784) < 1e-4 or abs(v_len - 0.392) < 1e-4:
        show_feedback(
            False,
            "분모에 n을 그대로 넣지 않았는지 확인해 보세요. 표본평균의 표준편차는 σ를 무엇으로 나누어야 할까요?",
        )
    else:
        show_feedback(
            False,
            "신뢰구간의 길이는 양쪽 팔을 합친 전체 폭입니다. 표에서 95% 신뢰구간의 길이 식을 다시 확인해 보세요.",
        )
elif st.session_state["p3_q1_done"]:
    show_feedback(True, "확인 완료: 신뢰도 95% 신뢰구간의 길이 L = 3.92g")

if st.session_state["p3_q1_done"]:
    st.markdown(
        "**(2) 신뢰도 95%를 그대로 유지하면서 더 정밀하게 추정하기 위해 신뢰구간의 길이를 절반(`1.96g`)으로 줄이려면, 과자를 몇 봉지($n$) 조사해야 할까요?**"
    )
    c2_in, c2_btn, _ = st.columns([1.5, 0.8, 2.8], vertical_alignment="bottom")
    with c2_in:
        ans_n = st.text_input("필요한 표본 크기 n", placeholder="예: 40", label_visibility="collapsed", key="in_p3_n")
    with c2_btn:
        chk_n = st.button("확인", key="btn_p3_n")

    if chk_n:
        v_n = parse_float(ans_n)
        if v_n is None:
            show_feedback(False, "숫자로 입력해 주세요.")
        elif abs(v_n - 100.0) < 1e-4:
            st.session_state["p3_q2_done"] = True
            show_feedback(
                True,
                "정답입니다. 신뢰구간의 길이는 √n에 반비례하므로, 길이를 1/2로 줄이려면 표본 크기 n을 4배(25 × 4 = 100봉지)로 늘려야 합니다.",
            )
        elif abs(v_n - 50.0) < 1e-4:
            show_feedback(
                False,
                "표본 크기 n을 2배로 늘려도 분모 √n은 2배가 되지 않습니다. 분모가 2배가 되려면 n은 몇 배가 되어야 할까요?",
            )
        else:
            show_feedback(
                False,
                "신뢰구간의 길이는 √n에 반비례합니다. 길이를 절반으로 줄이려면 분모 √n이 몇 배가 되어야 할지 생각해 보세요.",
            )
    elif st.session_state["p3_q2_done"]:
        show_feedback(True, "확인 완료: 필요한 표본의 크기 n = 100봉지")

if st.session_state["p3_q2_done"]:
    st.markdown('<div class="thin-rule"></div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-heading">모평균의 추정과 신뢰구간의 길이 정리</div>', unsafe_allow_html=True)
    st.markdown(
        "1. **신뢰도 95%의 의미**: 반복 추출하여 만든 신뢰구간들 중 약 95%가 모평균 $m$을 포함한다는 뜻입니다.\n"
        "2. **신뢰구간의 길이** $L = 2k\\dfrac{\\sigma}{\\sqrt{n}}$: 신뢰도를 높이면 **길어지고**, 표본의 크기 $n$을 크게 하면 $\\dfrac{1}{\\sqrt{n}}$에 비례하여 **짧아집니다**."
    )
    st.markdown('<div class="thin-rule"></div>', unsafe_allow_html=True)
    if st.button("다음 단계로 이동: 4. 형성평가 및 마무리 →", type="primary", key="go_page4"):
        st.switch_page("pages/4_형성평가_및_마무리.py")
