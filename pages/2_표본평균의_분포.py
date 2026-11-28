from __future__ import annotations

import textwrap

import streamlit as st
import streamlit.components.v1 as components

from ui_common import render_header

render_header(
    "2. 표본평균의 분포",
    "표본의 크기 n과 추출 횟수를 바꾸어 보며, 표본평균 X̄의 분포가 어떻게 될지 확인해봅시다.",
)


def build_clt_canvas_html() -> str:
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
            -webkit-user-select: none;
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
          select, button {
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
          select:hover, button:hover {
            border-color: var(--fg);
          }
          button.primary, button.seg-active {
            background: var(--active-bg);
            border-color: var(--active-bg);
            color: var(--active-fg);
          }
          button:disabled {
            opacity: 0.4;
            cursor: default;
          }
          label.chk {
            display: inline-flex;
            align-items: center;
            gap: 5px;
            font-size: 13px;
            color: var(--fg);
            cursor: pointer;
          }
          canvas {
            display: block;
            width: 100%;
            height: 500px;
          }
        </style>
        </head>
        <body>
        <div class="toolbar">
          <div class="group">
            <span class="lbl">모집단</span>
            <select id="popSel">
              <option value="normal" selected>정규분포 모집단</option>
              <option value="random">무작위 모집단 (비정규)</option>
            </select>
            <button id="btnReshape" type="button">모양 바꾸기</button>
          </div>

          <div class="group" id="nBtns">
            <span class="lbl">표본 크기 n</span>
            <button type="button" data-n="2" class="seg-active">2</button>
            <button type="button" data-n="5">5</button>
            <button type="button" data-n="10">10</button>
            <button type="button" data-n="30">30</button>
            <button type="button" data-n="50">50</button>
          </div>

          <div class="group">
            <button id="b1" type="button" class="primary">1번 추출</button>
            <button id="b10" type="button">+10번</button>
            <button id="b100" type="button">+100번</button>
            <button id="b1000" type="button">+1,000번</button>
            <button id="bReset" type="button">초기화</button>
          </div>

          <div class="group">
            <label class="chk"><input type="checkbox" id="chkCurve" checked />정규분포 곡선 보이기</label>
          </div>
        </div>

        <canvas id="cv"></canvas>

        <script>
        (function() {
          const cv = document.getElementById('cv');
          const ctx = cv.getContext('2d');
          const popSel = document.getElementById('popSel');
          const btnReshape = document.getElementById('btnReshape');
          const chkCurve = document.getElementById('chkCurve');
          const nButtons = Array.from(document.querySelectorAll('#nBtns button'));

          const PALETTES = {
            light: {
              text: '#18181B',
              muted: '#52525B',
              axis: '#A1A1AA',
              popFill: '#E4E4E7',
              popStroke: '#71717A',
              dot: '#2563EB',
              dotSub: '#93C5FD',
              dotMean: '#1D4ED8',
              hist: 'rgba(37, 99, 235, 0.76)',
              curve: '#18181B',
              mLine: '#DC2626',
            },
            dark: {
              text: '#F4F4F5',
              muted: '#A1A1AA',
              axis: '#52525B',
              popFill: 'rgba(161, 161, 170, 0.28)',
              popStroke: '#A1A1AA',
              dot: '#60A5FA',
              dotSub: 'rgba(147, 197, 253, 0.55)',
              dotMean: '#38BDF8',
              hist: 'rgba(56, 189, 248, 0.78)',
              curve: '#F4F4F5',
              mLine: '#F87171',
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

          const BINS = 21; // 0..20
          let popType = 'normal';
          let randomPresetIdx = 0;
          let nSize = 2;

          let popP = new Float64Array(BINS);
          let popCdf = new Float64Array(BINS);
          let popMean = 10, popVar = 16, popSd = 4;

          let means = [];
          let sumM = 0, sumM2 = 0;
          let bw = 0.5;
          let hist = [];
          let lastSample = null;

          let anim = null;
          let animQueue = 0;
          let raf = null;

          const H = 500;
          let W = 820;

          function makePop(type, bumpSeed) {
            const w = new Float64Array(BINS);
            if (type === 'normal') {
              for (let i = 0; i < BINS; i++) {
                const z = (i - 10) / 3.2;
                w[i] = Math.exp(-0.5 * z * z);
              }
            } else {
              const mode = bumpSeed % 3;
              if (mode === 0) {
                for (let i = 0; i < BINS; i++) {
                  const z1 = (i - 3.5) / 2.1;
                  const z2 = (i - 16.5) / 2.3;
                  w[i] = 0.08 + 1.1 * Math.exp(-0.5 * z1 * z1) + 0.95 * Math.exp(-0.5 * z2 * z2);
                }
              } else if (mode === 1) {
                for (let i = 0; i < BINS; i++) {
                  const x = (i + 1) / 2.6;
                  w[i] = Math.pow(x, 1.3) * Math.exp(-x * 0.8);
                }
              } else {
                const c1 = 2 + Math.random() * 6;
                const c2 = 11 + Math.random() * 7;
                for (let i = 0; i < BINS; i++) {
                  w[i] = 0.12
                    + (0.6 + Math.random() * 0.5) * Math.exp(-0.5 * Math.pow((i - c1) / 2.0, 2))
                    + (0.5 + Math.random() * 0.6) * Math.exp(-0.5 * Math.pow((i - c2) / 2.5, 2));
                }
              }
            }

            let s = 0;
            for (let i = 0; i < BINS; i++) s += w[i];
            let acc = 0, m = 0;
            for (let i = 0; i < BINS; i++) {
              popP[i] = w[i] / s;
              acc += popP[i];
              popCdf[i] = acc;
              m += i * popP[i];
            }
            popCdf[BINS - 1] = 1.0;
            let v = 0;
            for (let i = 0; i < BINS; i++) v += (i - m) * (i - m) * popP[i];
            popMean = m;
            popVar = v;
            popSd = Math.sqrt(v);
            btnReshape.disabled = (type !== 'random');
          }

          function pickOne() {
            const u = Math.random();
            let lo = 0, hi = BINS - 1;
            while (lo < hi) {
              const mid = (lo + hi) >> 1;
              if (popCdf[mid] < u) lo = mid + 1;
              else hi = mid;
            }
            return lo;
          }

          function pickSample(n) {
            const vals = new Array(n);
            let s = 0;
            for (let i = 0; i < n; i++) {
              const v = pickOne();
              vals[i] = v;
              s += v;
            }
            return { vals, mean: s / n };
          }

          function resetMeans() {
            anim = null;
            animQueue = 0;
            means = [];
            sumM = 0;
            sumM2 = 0;
            lastSample = null;
            bw = nSize <= 5 ? 0.5 : 0.25;
            hist = new Array(Math.round(20.5 / bw) + 1).fill(0);
          }

          function pushMean(m) {
            means.push(m);
            sumM += m;
            sumM2 += m * m;
            const b = Math.max(0, Math.min(hist.length - 1, Math.round(m / bw)));
            hist[b] += 1;
          }

          function finishAnim() {
            if (anim && !anim.done) {
              pushMean(anim.sample.mean);
              lastSample = anim.sample;
              anim.done = true;
            }
            anim = null;
          }

          function startAnim(sample, dur) {
            const sorted = sample.vals.slice().sort((a, b) => a - b);
            const cnt = {};
            const pts = sorted.map((v) => {
              const c = cnt[v] || 0;
              cnt[v] = c + 1;
              return { v, c };
            });
            anim = { sample, pts, t0: performance.now(), dur, done: false };
            lastSample = sample;
            loop();
          }

          function runAnimated(times) {
            finishAnim();
            animQueue = Math.max(0, times - 1);
            startAnim(pickSample(nSize), times > 1 ? 260 : 980);
          }

          function runBatch(times) {
            finishAnim();
            animQueue = 0;
            let s = null;
            for (let i = 0; i < times; i++) {
              s = pickSample(nSize);
              pushMean(s.mean);
            }
            lastSample = s;
            draw(performance.now());
          }

          function loop() {
            if (raf === null) raf = requestAnimationFrame(step);
          }

          function step(now) {
            raf = null;
            let more = false;
            if (anim) {
              const p = Math.min(1, (now - anim.t0) / anim.dur);
              if (p >= 0.95 && !anim.done) {
                pushMean(anim.sample.mean);
                anim.done = true;
              }
              if (p >= 1) {
                anim = null;
                if (animQueue > 0) {
                  animQueue -= 1;
                  startAnim(pickSample(nSize), 240);
                  more = true;
                }
              } else {
                more = true;
              }
            }
            draw(now);
            if (more) loop();
          }

          function layout() {
            const sideW = W < 640 ? 0 : 210;
            const plotL = 12;
            const plotR = W - sideW - (sideW > 0 ? 20 : 12);
            const plotW = Math.max(240, plotR - plotL);
            const infoX = plotR + 18;
            return {
              sideW, plotL, plotR, plotW, infoX,
              r1Top: 16, r1Base: 126,
              r2Top: 146, r2Base: 232,
              r3Top: 254, r3Base: 462
            };
          }

          function xPx(v, L) {
            return L.plotL + ((v + 0.5) / 21.0) * L.plotW;
          }

          function easeOut(t) { return 1 - Math.pow(1 - t, 3); }
          function easeInOut(t) { return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }

          function draw(now) {
            const P = syncTheme();
            const L = layout();
            ctx.clearRect(0, 0, W, H);

            // 1) 모집단
            ctx.fillStyle = P.text;
            ctx.font = '600 13px Pretendard, sans-serif';
            ctx.textAlign = 'left';
            ctx.fillText('모집단 X의 분포', L.plotL, L.r1Top + 12);

            let maxP = 0;
            for (let i = 0; i < BINS; i++) if (popP[i] > maxP) maxP = popP[i];
            maxP = Math.max(maxP, 0.05);
            const barW = Math.max(4, (L.plotW / BINS) * 0.72);
            const maxH1 = L.r1Base - (L.r1Top + 26);

            for (let i = 0; i < BINS; i++) {
              const cx = xPx(i, L);
              const bh = (popP[i] / maxP) * maxH1;
              ctx.fillStyle = P.popFill;
              ctx.strokeStyle = P.popStroke;
              ctx.lineWidth = 1;
              ctx.fillRect(cx - barW / 2, L.r1Base - bh, barW, bh);
              ctx.strokeRect(cx - barW / 2, L.r1Base - bh, barW, bh);
            }
            drawAxisLine(L.plotL, L.plotR, L.r1Base, P);

            if (L.sideW > 0) {
              drawInfoBlock(L.infoX, L.r1Top + 14, P, [
                ['원래의 평균(모평균) m', popMean.toFixed(2)],
                ['원래의 표준편차(모표준편차) σ', popSd.toFixed(2)],
              ]);
            }

            // 2) 추출된 표본 n개 -> 표본평균 X̄
            ctx.fillStyle = P.text;
            ctx.font = '600 13px Pretendard, sans-serif';
            ctx.textAlign = 'left';
            ctx.fillText('추출한 표본 (크기 n = ' + nSize + ')', L.plotL, L.r2Top + 12);
            const laneY = L.r2Base - 22;
            drawAxisLine(L.plotL, L.plotR, laneY, P);

            if (anim) {
              const p = Math.min(1, (now - anim.t0) / anim.dur);
              const xmPx = xPx(anim.sample.mean, L);
              if (p < 0.74) {
                const dT = easeOut(Math.min(1, p / 0.34));
                const cT = p < 0.42 ? 0 : easeInOut(Math.min(1, (p - 0.42) / 0.32));
                for (const pt of anim.pts) {
                  const sx = xPx(pt.v, L);
                  const sy0 = L.r1Base - 8;
                  const sy1 = laneY - 6 - Math.min(pt.c, 4) * 7;
                  const cy = p < 0.34 ? sy0 + (sy1 - sy0) * dT : sy1 + ((laneY - 6) - sy1) * cT;
                  const cx = sx + (xmPx - sx) * cT;
                  ctx.fillStyle = P.dot;
                  ctx.beginPath();
                  ctx.arc(cx, cy, 4, 0, Math.PI * 2);
                  ctx.fill();
                }
              } else {
                const fT = easeInOut((p - 0.74) / 0.26);
                const cy = (laneY - 6) + ((L.r3Base - 6) - (laneY - 6)) * fT;
                ctx.fillStyle = P.dotMean;
                ctx.beginPath();
                ctx.arc(xmPx, cy, 5.5, 0, Math.PI * 2);
                ctx.fill();
              }
              if (L.sideW > 0) {
                drawInfoBlock(L.infoX, L.r2Top + 14, P, [
                  ['방금 뽑은 ' + nSize + '개의 평균', anim.sample.mean.toFixed(2)],
                ]);
              }
            } else if (lastSample) {
              const cnt = {};
              for (const v of lastSample.vals) {
                const c = cnt[v] || 0;
                cnt[v] = c + 1;
                ctx.fillStyle = P.dotSub;
                ctx.beginPath();
                ctx.arc(xPx(v, L), laneY - 6 - Math.min(c, 4) * 7, 3.6, 0, Math.PI * 2);
                ctx.fill();
              }
              const xmPx = xPx(lastSample.mean, L);
              ctx.fillStyle = P.dotMean;
              ctx.beginPath();
              ctx.arc(xmPx, laneY - 6, 5.2, 0, Math.PI * 2);
              ctx.fill();

              if (L.sideW > 0) {
                drawInfoBlock(L.infoX, L.r2Top + 14, P, [
                  ['방금 뽑은 ' + nSize + '개의 평균', lastSample.mean.toFixed(2)],
                ]);
              }
            }

            // 3) 표본평균 X̄의 분포
            const k = means.length;
            ctx.fillStyle = P.text;
            ctx.font = '600 13px Pretendard, sans-serif';
            ctx.textAlign = 'left';
            ctx.fillText('표본평균 X̄의 분포 (누적 ' + k.toLocaleString() + '번)', L.plotL, L.r3Top + 12);

            const theoSd = popSd / Math.sqrt(nSize);
            let maxHistP = 0;
            if (k > 0) {
              for (let i = 0; i < hist.length; i++) {
                const pr = hist[i] / k;
                if (pr > maxHistP) maxHistP = pr;
              }
            }
            const theoPeak = (1 / (theoSd * Math.sqrt(2 * Math.PI))) * bw;
            const yMax = Math.max(maxHistP, theoPeak) * 1.15;
            const maxH3 = L.r3Base - (L.r3Top + 26);

            if (k > 0) {
              const hBarW = Math.max(2, (bw / 21.0) * L.plotW - 0.8);
              ctx.fillStyle = P.hist;
              for (let i = 0; i < hist.length; i++) {
                if (hist[i] === 0) continue;
                const cx = xPx(i * bw, L);
                const bh = ((hist[i] / k) / yMax) * maxH3;
                ctx.fillRect(cx - hBarW / 2, L.r3Base - bh, hBarW, bh);
              }
            }

            if (chkCurve.checked && theoSd > 0.02) {
              ctx.strokeStyle = P.curve;
              ctx.lineWidth = 1.8;
              ctx.beginPath();
              for (let s = 0; s <= 160; s++) {
                const vx = (s / 160) * 20;
                const z = (vx - popMean) / theoSd;
                const bp = (1 / (theoSd * Math.sqrt(2 * Math.PI))) * Math.exp(-0.5 * z * z) * bw;
                const py = L.r3Base - (bp / yMax) * maxH3;
                const px = xPx(vx, L);
                if (s === 0) ctx.moveTo(px, py);
                else ctx.lineTo(px, py);
              }
              ctx.stroke();
            }

            drawAxisTicks(L.plotL, L.plotR, L.r3Base, L, P);

            // 모평균 m 수직 점선
            const mPx = xPx(popMean, L);
            ctx.save();
            ctx.strokeStyle = P.mLine;
            ctx.lineWidth = 1.6;
            ctx.setLineDash([4, 4]);
            ctx.beginPath();
            ctx.moveTo(mPx, L.r1Top + 18);
            ctx.lineTo(mPx, L.r3Base);
            ctx.stroke();
            ctx.setLineDash([]);
            ctx.fillStyle = P.mLine;
            ctx.font = '600 12px Pretendard, sans-serif';
            ctx.textAlign = 'left';
            ctx.fillText('m = ' + popMean.toFixed(1), mPx + 5, L.r1Top + 26);
            ctx.restore();

            if (L.sideW > 0) {
              const empMean = k > 0 ? (sumM / k).toFixed(2) : '—';
              const empSd = k > 1
                ? Math.sqrt(Math.max(0, (sumM2 - (sumM * sumM) / k) / (k - 1))).toFixed(2)
                : '—';
              drawInfoBlock(L.infoX, L.r3Top + 14, P, [
                ['모은 평균들의 평균', empMean],
                ['원래의 평균(모평균)', popMean.toFixed(2)],
                ['모은 평균들의 표준편차', empSd],
                ['이론상 표준편차', theoSd.toFixed(2)],
              ]);
            }
          }

          function drawAxisLine(x1, x2, y, P) {
            ctx.strokeStyle = P.axis;
            ctx.lineWidth = 1;
            ctx.beginPath();
            ctx.moveTo(x1, y);
            ctx.lineTo(x2, y);
            ctx.stroke();
          }

          function drawAxisTicks(x1, x2, y, L, P) {
            drawAxisLine(x1, x2, y, P);
            ctx.fillStyle = P.muted;
            ctx.font = '500 12px Pretendard, sans-serif';
            ctx.textAlign = 'center';
            for (let v = 0; v <= 20; v += 5) {
              const px = xPx(v, L);
              ctx.beginPath();
              ctx.moveTo(px, y);
              ctx.lineTo(px, y + 5);
              ctx.stroke();
              ctx.fillText(String(v), px, y + 19);
            }
          }

          function drawInfoBlock(x, y, P, rows) {
            let cy = y;
            for (const [k, v] of rows) {
              ctx.fillStyle = P.muted;
              ctx.font = '500 12.5px Pretendard, sans-serif';
              ctx.textAlign = 'left';
              ctx.fillText(k, x, cy);

              ctx.fillStyle = P.text;
              ctx.font = '600 13px Pretendard, sans-serif';
              ctx.textAlign = 'right';
              ctx.fillText(v, W - 6, cy);
              cy += 23;
            }
          }

          popSel.addEventListener('change', () => {
            popType = popSel.value;
            makePop(popType, randomPresetIdx);
            resetMeans();
            runAnimated(1);
          });
          btnReshape.addEventListener('click', () => {
            randomPresetIdx += 1;
            makePop('random', randomPresetIdx);
            resetMeans();
            runAnimated(1);
          });
          nButtons.forEach((btn) => {
            btn.addEventListener('click', () => {
              nButtons.forEach((b) => b.classList.remove('seg-active'));
              btn.classList.add('seg-active');
              nSize = parseInt(btn.getAttribute('data-n'), 10);
              resetMeans();
              runAnimated(1);
            });
          });
          document.getElementById('b1').addEventListener('click', () => runAnimated(1));
          document.getElementById('b10').addEventListener('click', () => runAnimated(10));
          document.getElementById('b100').addEventListener('click', () => runBatch(100));
          document.getElementById('b1000').addEventListener('click', () => runBatch(1000));
          document.getElementById('bReset').addEventListener('click', () => {
            resetMeans();
            draw(performance.now());
          });
          chkCurve.addEventListener('change', () => draw(performance.now()));

          if (window.matchMedia) {
            window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => draw(performance.now()));
          }
          try {
            if (window.parent && window.parent.document) {
              new MutationObserver(() => draw(performance.now())).observe(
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
            draw(performance.now());
          }
          if (typeof ResizeObserver !== 'undefined') {
            new ResizeObserver(resize).observe(document.body);
          } else {
            window.addEventListener('resize', resize);
          }

          makePop(popType, randomPresetIdx);
          resetMeans();
          resize();
          runAnimated(1);
        })();
        </script>
        </body>
        </html>
        """
    )


if "p2_done" not in st.session_state:
    st.session_state["p2_done"] = False

st.markdown(
    "먼저 **정규분포 모집단**에서 표본의 크기 $n$을 바꾸어 보며 분포를 확인한 뒤, **무작위 모집단 (비정규)** 으로 바꾸어 $n$을 `2 → 10 → 30`으로 키우며 `+1,000번`을 눌러 보세요.  \n"
    "추출된 표본평균 $\\bar{X}$들이 모여서 만드는 히스토그램의 **중심**, **퍼짐 정도**, **모양**이 어떻게 달라지는지 관찰합니다."
)

components.html(build_clt_canvas_html(), height=575, scrolling=False)

# ---------------------------------------------------------------------------
# 귀납적 탐구 확인 질문 (정답 시 정리 및 다음 페이지 이동 공개)
# ---------------------------------------------------------------------------
st.markdown('<div class="thin-rule"></div>', unsafe_allow_html=True)
st.markdown('<div class="sub-heading">실험 결과 정리하기</div>', unsafe_allow_html=True)

q1_choices = [
    "중심이 오른쪽으로 커지고, 좌우 폭도 넓어진다.",
    "중심은 모평균 m 근처로 일정하고, 좌우 폭(표준편차)은 좁아진다.",
    "중심과 좌우 폭 모두 n의 크기와 관계없이 일정하다.",
]
q2_choices = [
    "원래 모집단과 똑같은 비대칭 모양을 그대로 유지한다.",
    "모평균 m을 중심으로 하는 종 모양(정규분포)에 가까워진다.",
    "모든 구간에서 높이가 같은 평평한 모양이 된다.",
]

st.markdown("**(1) 표본의 크기 $n$을 `2`에서 `30`, `50`으로 키웠을 때, $\\bar{X}$ 분포의 중심과 좌우 폭은 어떻게 변했나요?**")
ans1 = st.radio("탐구 질문 1", q1_choices, index=None, label_visibility="collapsed", key="p2_q1")
slot1 = st.empty()

st.markdown("**(2) 모집단이 정규분포가 아닌 무작위 모양일 때, $n$을 `30` 이상으로 크게 하여 반복 추출하면 히스토그램은 어떤 모양에 가까워지나요?**")
ans2 = st.radio("탐구 질문 2", q2_choices, index=None, label_visibility="collapsed", key="p2_q2")
slot2 = st.empty()

if st.button("탐구 내용 확인", key="btn_p2_check"):
    ok1 = ans1 == q1_choices[1]
    ok2 = ans2 == q2_choices[1]

    if ans1 is None:
        slot1.warning("보기를 선택해 주세요.")
    elif ok1:
        slot1.success("정답입니다. 표본 크기 n이 커져도 중심은 모평균 m으로 같고, 표준편차는 σ/√n으로 줄어듭니다.")
    elif ans1 == q1_choices[0]:
        slot1.warning("막대의 세로 높이가 높아지는 것을 평균이 커진다고 오해하기 쉽습니다. 가로축의 중심 위치(빨간 점선 m)를 확인해 보세요.")
    else:
        slot1.warning("n=2일 때와 n=30일 때 파란 히스토그램이 가로로 얼마나 퍼져 있는지 비교해 보세요.")

    if ans2 is None:
        slot2.warning("보기를 선택해 주세요.")
    elif ok2:
        slot2.success("정답입니다. 모집단이 정규분포가 아니더라도 n이 충분히 크면 정규분포에 가까워집니다(중심극한정리).")
    else:
        slot2.warning("시뮬레이터에서 무작위 모집단과 n=30을 고른 뒤 [+1,000번]을 눌러 정규분포 곡선과 비교해 보세요.")

    if ok1 and ok2:
        st.session_state["p2_done"] = True

if st.session_state["p2_done"]:
    st.markdown('<div class="thin-rule"></div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-heading">표본평균의 분포 정리</div>', unsafe_allow_html=True)
    st.markdown(
        "모평균이 $m$, 모분산이 $\\sigma^2$인 모집단에서 크기가 $n$인 표본을 임의추출할 때"
    )
    st.latex(r"E(\bar{X}) = m, \qquad V(\bar{X}) = \frac{\sigma^2}{n}, \qquad \sigma(\bar{X}) = \frac{\sigma}{\sqrt{n}}")
    st.markdown(
        "- 모집단이 정규분포 $N(m, \\sigma^2)$을 따르면, $\\bar{X}$는 정규분포 $N\\!\\left(m, \\frac{\\sigma^2}{n}\\right)$을 따릅니다.\n"
        "- 모집단이 정규분포가 아니더라도 표본의 크기 $n$이 충분히 크면(보통 $n \\ge 30$), $\\bar{X}$는 근사적으로 정규분포 $N\\!\\left(m, \\frac{\\sigma^2}{n}\\right)$을 따릅니다."
    )

    if st.button("다음 단계로 이동: 3. 모평균의 추정과 신뢰구간 →", type="primary", key="go_page3"):
        st.switch_page("pages/3_모평균의_추정과_신뢰구간.py")
