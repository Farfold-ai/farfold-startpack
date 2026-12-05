/* QuantLab 화면 코드
 *
 * 흐름: [백테스트 실행] 버튼 → 서버에 /api/run 요청 한 번 → 받은 결과(JSON) 하나로 화면의 모든 섹션을 그립니다.
 * 계산은 전부 파이썬(quantlab/)이 하고, 이 파일은 숫자를 표·차트·문장으로 보여 주기만 합니다.
 * 차트는 Chart.js(index.html에서 불러옴)를 씁니다.
 */
// 전체를 함수 하나로 감싸서, 이 파일의 변수가 다른 스크립트와 섞이지 않게 합니다.
(() => {
  // 자주 쓰는 작은 도구들
  // $('#id'): 화면 요소 하나 찾기
  const $ = (s, r = document) => r.querySelector(s);
  // esc: 서버·사용자에게서 온 글자를 화면에 넣기 전에 <, > 같은 기호를 바꿉니다(글자가 HTML 코드로 실행되지 않게).
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  // amt: 금액을 반올림해 천 단위 쉼표로 (16547634 → 16,547,634)
  const amt = v => v == null ? '—' : Math.round(v).toLocaleString('ko-KR');
  // pct: 비율을 퍼센트 글자로 (0.655 → +65.5%)
  const pct = (v, d = 1) => v == null ? '—' : (v > 0 ? '+' : '') + (v * 100).toFixed(d) + '%';
  // css: app.css에 정한 색 변수 값을 읽습니다. 차트 색을 밝은/어두운 화면에 맞추려고 씁니다.
  const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
  // charts: 그려 둔 차트들(다시 그릴 때 이전 것을 지우려고 보관). meta: 전략 목록, last: 마지막 백테스트 결과
  const charts = {};
  let meta = null, last = null;

  // 서버 요청 도우미: 실패하면 서버가 보낸 한국어 메시지(detail)를 오류로 던집니다.
  async function api(path, opt) {
    const r = await fetch(path, opt);
    const j = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(j.detail || `요청 실패 (${r.status})`);
    return j;
  }

  /* ---------- theme ---------- */
  // 지난번에 고른 화면 밝기를 브라우저에 저장해 두었다가 다시 씁니다.
  try { const t = localStorage.getItem('ql-theme'); if (t) document.documentElement.dataset.theme = t; } catch (_) {}
  $('#theme').addEventListener('click', () => {
    const t = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
    document.documentElement.dataset.theme = t;
    try { localStorage.setItem('ql-theme', t); } catch (_) {}
    // 색이 바뀌었으니 차트를 새 색으로 다시 그립니다.
    if (last) renderAll(last);
  });

  // 설정값 이름(n, fast, slow)과 전략 이름(sma…)을 화면에 보일 한국어로 바꾸는 표
  const names = { n: '기간(일)', fast: '단기 이평선', slow: '장기 이평선' };
  const ruleNames = { sma: '이평선', cross: '골든크로스', momentum: '모멘텀' };
  /* ---------- form ---------- */
  // 고른 전략의 설정값 입력칸을 만듭니다. 이평선은 1칸(기간), 골든크로스는 2칸(단기·장기).
  function paramInputs() {
    const rule = $('#rule').value, p = meta.rules[rule].params;
    $('#paramBox').innerHTML = `<label>${Object.keys(p).map(k => names[k]).join(' · ')}</label><div class="paramrow">` +
      Object.entries(p).map(([k, v]) => `<input type="number" min="1" max="400" data-p="${k}" value="${v}" aria-label="${names[k]}">`).join('') + '</div>';
  }
  // params(): 설정값 입력칸의 숫자를 모읍니다. req(): 서버에 보낼 입력 전체를 모읍니다(빈 날짜는 null).
  const params = () => Object.fromEntries([...document.querySelectorAll('[data-p]')].map(i => [i.dataset.p, +i.value]));
  const req = () => ({ ticker: $('#ticker').value.trim(), start: $('#start').value || null, end: $('#end').value || null,
    rule: $('#rule').value, params: params(), cost: +$('#cost').value, limit: +$('#limit').value, refresh: $('#refresh').checked });

  // 자주 쓰는 종목 버튼을 누르면 종목 코드 칸에 채워 넣습니다.
  $('#chips').addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    $('#ticker').value = b.dataset.t;
    document.querySelectorAll('#chips button').forEach(x => x.setAttribute('aria-pressed', x === b));
  });

  // 입력 아래 안내 줄을 바꿉니다. err=true면 오류 색으로.
  function status(html, err) { const s = $('#status'); s.innerHTML = html; s.classList.toggle('err', !!err); }

  // [백테스트 실행]: 버튼을 잠그고 → 서버에 요청 → 모든 섹션을 그리고 → 결과 맨 위로 이동합니다.
  $('#run').addEventListener('submit', async e => {
    // 폼의 기본 동작(페이지 새로고침)을 막고 직접 처리합니다.
    e.preventDefault();
    const go = $('#go'); go.disabled = true; go.textContent = '실행 중…';
    status(`<b>${esc(req().ticker.toUpperCase())}</b> 주가를 받아 백테스트를 실행하는 중입니다…`);
    try {
      last = await api('/api/run', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(req()) });
      renderAll(last);
      const a = last.result.table.after;
      status(`<b>${esc(last.source.ticker)}</b> · ${last.period.first} ~ ${last.period.last} · ${a.days.toLocaleString()}거래일 백테스트 완료`);
      $('#ledgerAdd').disabled = false;
      $('#s-data').scrollIntoView({ block: 'start' });
    } catch (err) { status(esc(err.message), true); }
    // 성공하든 실패하든 버튼을 다시 풀어 줍니다.
    finally { go.disabled = false; go.textContent = '백테스트 실행'; $('#refresh').checked = false; }
  });
  // 손실 한도 값을 바꾸면 같은 입력으로 백테스트를 다시 실행합니다.
  $('#limit').addEventListener('change', () => last && $('#run').requestSubmit());

  /* ---------- charts ---------- */
  // 차트 그리기 공통 함수: 축·글자 색·툴팁 같은 공통 설정을 여기 한곳에 모아 둡니다.
  function draw(id, cfg) {
    if (!window.Chart) return;
    // 같은 자리에 차트를 다시 그릴 때는 이전 차트를 먼저 지워야 겹치지 않습니다.
    charts[id]?.destroy();
    const grid = css('--line'), tick = css('--muted');
    cfg.options = Object.assign({
      responsive: true, maintainAspectRatio: false, animation: matchMedia('(prefers-reduced-motion: reduce)').matches ? false : { duration: 500 },
      // 마우스를 올린 날짜의 모든 선 값을 툴팁 하나에 함께 보여 줍니다.
      interaction: { mode: 'index', intersect: false },
      plugins: { legend: { labels: { color: css('--text-2'), boxWidth: 12, usePointStyle: true } },
        tooltip: { callbacks: { label: c => `${c.dataset.label}: ${c.dataset.fmt ? c.dataset.fmt(c.parsed.y) : amt(c.parsed.y)}` } } },
      // 가로축 날짜는 화면이 좁으면 4개, 넓으면 8개까지만 보여 줘 글자가 겹치지 않게 합니다.
      scales: { x: { ticks: { color: tick, maxTicksLimit: innerWidth < 600 ? 4 : 8, maxRotation: 0 }, grid: { color: grid } },
                y: { ticks: { color: tick, callback: v => cfg.yfmt ? cfg.yfmt(v) : amt(v) }, grid: { color: grid } } },
    }, cfg.options || {});
    charts[id] = new Chart($('#' + id), cfg);
  }
  // 선 하나(데이터셋)를 만드는 도우미. 점은 숨기고(pointRadius 0) 꺾은선 그대로(tension 0) 그립니다.
  const line = (label, data, color, extra = {}) => ({ label, data, borderColor: color, backgroundColor: color, borderWidth: 1.8, pointRadius: 0, tension: 0, ...extra });

  /* ---------- sections ---------- */
  // 서버 결과 하나(d)로 섹션을 차례로 그립니다. 함수 이름 = 화면 섹션.
  function renderAll(d) {
    renderData(d); renderResult(d); renderCost(d); renderCompare(d); renderOos(d); renderLimit(d); renderChecks(d);
    document.querySelectorAll('#rail a').forEach(a => a.classList.add('done'));
  }

  // KIT 02 주가와 보유 구간: 정리한 데이터 문제가 있으면 한 줄로 알리고, 수정 종가 선 위에 보유 구간을 색칠합니다.
  function renderData(d) {
    const c = d.check, fixes = [!c.sorted && '날짜 순서', c.duplicates && `중복 ${c.duplicates}일`, c.missingClose && `빈 종가 ${c.missingClose}일`,
      c.nonPositive && `0 이하 가격 ${c.nonPositive}일`].filter(Boolean);
    $('#dataBody').innerHTML = `
      ${fixes.length ? `<p class="note">데이터 정리 후 계산: ${fixes.join(' · ')}</p>` : ''}
      <div class="chart"><canvas id="cPrice" role="img" aria-label="${esc(d.source.ticker)} 수정 종가와 보유 구간"></canvas></div>
      <p class="note">${esc(d.source.source)} · ${esc(d.source.fetchedAt)} 기준 · 색칠된 구간이 보유 구간입니다.</p>`;
    // 보유한 날은 차트 꼭대기(max)까지 채운 계단 막대로, 현금인 날은 비워서(null) 띠처럼 보이게 합니다.
    const r = d.result, max = Math.max(...r.close);
    draw('cPrice', { type: 'line', data: { labels: r.dates, datasets: [
      line('수정 종가', r.close, css('--s2'), { fmt: v => v.toLocaleString('ko-KR', { maximumFractionDigits: 2 }) }),
      { label: '보유 구간', data: r.held.map(h => h ? max : null), stepped: true, fill: 'origin', borderWidth: 0, pointRadius: 0,
        backgroundColor: css('--accent-soft'), spanGaps: false, fmt: v => v ? '보유' : '현금' },
    ] }, yfmt: v => v.toLocaleString('ko-KR') });
  }

  // KIT 03–04 백테스트 결과: 핵심 숫자 4칸 → 평가금액 차트 → 낙폭 차트 → 결과표(차감 전·후·단순 보유).
  function renderResult(d) {
    const r = d.result, b = r.table.before, a = r.table.after, bh = r.buyHold;
    const rows = [['최종 평가금액', amt(b.end), amt(a.end), amt(bh.end)], ['누적 수익률', pct(b.return), pct(a.return), pct(bh.return)],
      ['연평균 수익률(CAGR)', pct(b.cagr), pct(a.cagr), pct(bh.cagr)], ['연 변동성', pct(b.vol, 1).replace('+', ''), pct(a.vol).replace('+', ''), pct(bh.vol).replace('+', '')],
      ['최대 낙폭(MDD)', pct(b.mdd), pct(a.mdd), pct(bh.mdd)], ['거래일', b.days.toLocaleString(), a.days.toLocaleString(), bh.days.toLocaleString()]];
    $('#resultBody').innerHTML = `
      <div class="metrics">
        <div class="metric lead-m"><span>최종 평가금액 (초기 투자금 10,000,000 · 수수료 차감 후)</span><b>${amt(a.end)}</b><small>누적 ${pct(a.return)} · 연평균 ${pct(a.cagr)}</small></div>
        <div class="metric"><span>최대 낙폭(MDD)</span><b>${pct(a.mdd)}</b><small>고점 대비 최대 하락률</small></div>
        <div class="metric"><span>매매 횟수</span><b>${r.switches}번</b><small>매수 ${r.buys} · 매도 ${r.sells}</small></div>
        <div class="metric"><span>실제 누적 거래 비용</span><b>${amt(r.feesPaid)}</b><small>${(d.cost * 100).toFixed(2)}% × ${r.switches}번 · 그때 평가금액 기준</small></div>
        <div class="metric"><span>거래 비용 영향</span><b>${amt(r.costImpact)}</b><small>차감 전 − 차감 후 · 최종 평가금액의 ${(r.costImpactPct * 100).toFixed(1)}%</small></div>
      </div>
      <div class="chart"><canvas id="cEq" role="img" aria-label="수수료 차감 전·후 평가금액과 단순 보유 평가금액"></canvas></div>
      <div class="chart sm"><canvas id="cDd" role="img" aria-label="고점 대비 낙폭"></canvas></div>
      <div class="scroll"><table class="tbl"><thead><tr><th>항목</th><th>수수료 차감 전</th><th>수수료 차감 후</th><th>단순 보유</th></tr></thead>
        <tbody>${rows.map(x => `<tr><td>${x[0]}</td><td>${x[1]}</td><td>${x[2]}</td><td>${x[3]}</td></tr>`).join('')}</tbody></table></div>
      <p class="note">전략: ${esc(meta.rules[d.rule].label)} · ${Object.values(d.params).join('/')}일 · 당일 종가로 신호, 다음 거래일부터 반영 · 단순 보유(Buy & Hold)는 첫날 매수 후 끝까지 보유, 거래 비용 미반영(전략과 비용 조건이 같지 않음).</p>`;
    // 단순 보유 선: 첫날 종가 대비 주가 비율 × 초기 투자금(첫날 사서 끝까지 들고 있었을 때)
    const bhLine = r.close.map(c => c / r.close[0] * 10_000_000);
    draw('cEq', { type: 'line', data: { labels: r.dates, datasets: [
      line('수수료 차감 후', r.net, css('--s1'), { borderWidth: 2.4 }), line('수수료 차감 전', r.gross, css('--s2')),
      line('단순 보유', bhLine, css('--s3'), { borderDash: [5, 4] }),
    ] } });
    draw('cDd', { type: 'line', data: { labels: r.dates, datasets: [
      line('낙폭', r.drawdown, css('--s2'), { fill: 'origin', backgroundColor: css('--primary-soft'), fmt: v => pct(v) }),
    ] }, yfmt: v => Math.round(v * 100) + '%', options: { plugins: { legend: { display: false } } } });
  }

  // KIT 05 수수료: 수수료 다섯 가지의 최종 평가금액 막대와 표. 지금 고른 수수료를 강조합니다.
  function renderCost(d) {
    const g = d.costs;
    $('#costBody').innerHTML = `
      <div class="grid2"><div class="chart"><canvas id="cCost" role="img" aria-label="수수료별 최종 평가금액 막대"></canvas></div>
      <div class="scroll"><table class="tbl"><thead><tr><th>수수료</th><th>최종 평가금액</th><th>수수료 없을 때와 차이</th><th>MDD</th></tr></thead><tbody>
      ${g.map(x => `<tr class="${x.cost === d.cost ? 'hl' : ''}"><td>${(x.cost * 100).toFixed(2)}%</td><td>${amt(x.table.after.end)}</td><td>${amt(x.table.after.end - x.table.before.end)}</td><td>${pct(x.table.after.mdd)}</td></tr>`).join('')}
      </tbody></table><p class="note">매매 횟수 ${d.result.switches}번은 같고 수수료만 바뀝니다. 강조한 줄이 지금 선택한 수수료입니다.</p></div></div>`;
    draw('cCost', { type: 'bar', data: { labels: g.map(x => (x.cost * 100).toFixed(2) + '%'), datasets: [
      { label: '최종 평가금액', data: g.map(x => x.table.after.end), backgroundColor: g.map(x => x.cost === d.cost ? css('--s1') : css('--s3')), borderRadius: 4 },
    ] }, options: { plugins: { legend: { display: false } } } });
  }

  // KIT 06 전략 비교: 기간만 바꾼 설정들의 평가금액 선과 표. 최종 평가금액 1등(best)을 강조합니다.
  function renderCompare(d) {
    const rows = d.compare, label = p => Object.values(p).join('/') + '일';
    const best = rows.reduce((m, x, i) => x.table.after.end > rows[m].table.after.end ? i : m, 0);
    $('#compareBody').innerHTML = `
      <div class="chart"><canvas id="cCmp" role="img" aria-label="기간별 평가금액 추이"></canvas></div>
      <div class="scroll"><table class="tbl"><thead><tr><th>기간</th><th>최종 평가금액</th><th>CAGR</th><th>MDD</th><th>매매 횟수</th></tr></thead><tbody>
      ${rows.map((x, i) => `<tr class="${i === best ? 'hl' : ''}"><td>${label(x.params)}</td><td>${amt(x.table.after.end)}</td><td>${pct(x.table.after.cagr)}</td><td>${pct(x.table.after.mdd)}</td><td>${x.switches}</td></tr>`).join('')}
      </tbody></table></div><p class="note">강조한 줄이 이 기간 최종 평가금액이 가장 큰 설정입니다. 결과를 보고 고른 설정은 성과가 부풀려지기 쉬워(과최적화), 다음 단계에서 검증 구간으로 다시 확인합니다.</p>`;
    const pal = [css('--s3'), css('--s2'), css('--s1'), css('--warn'), css('--text-2')];
    draw('cCmp', { type: 'line', data: { labels: d.result.dates, datasets: rows.map((x, i) => line(label(x.params), x.net, pal[i % pal.length], { borderWidth: i === best ? 2.4 : 1.4 })) } });
  }

  // KIT 07 아웃오브샘플 검증: 학습 구간에서 고른 1위 설정이 검증 구간에서 몇 위였는지 나란히 보여 줍니다.
  function renderOos(d) {
    const o = d.oos, label = p => Object.values(p).join('/') + '일';
    $('#oosBody').innerHTML = `
      <div class="metrics">
        <div class="metric"><span>학습 구간 (인샘플)</span><b>${o.inDays.toLocaleString()}일</b><small>~ ${o.splitDate} 전날</small></div>
        <div class="metric"><span>검증 구간 (아웃오브샘플)</span><b>${o.outDays.toLocaleString()}일</b><small>${o.splitDate} ~</small></div>
        <div class="metric lead-m"><span>학습 구간 1위 설정</span><b>${label(o.rows[o.picked].params)}</b><small>검증 구간 수익률 ${pct(o.rows[o.picked].out.return)} · MDD ${pct(o.rows[o.picked].out.mdd)}</small></div>
      </div>
      <div class="scroll"><table class="tbl"><thead><tr><th>기간</th><th>학습 구간 평가금액</th><th>순위</th><th>검증 구간 평가금액</th><th>순위</th></tr></thead><tbody>
      ${(() => { const rk = k => { const s = o.rows.map((x, i) => [x[k].end, i]).sort((a, b) => b[0] - a[0]); return Object.fromEntries(s.map(([, i], r) => [i, r + 1])); };
        const ri = rk('in'), ro = rk('out');
        return o.rows.map((x, i) => `<tr class="${i === o.picked ? 'hl' : ''}"><td>${label(x.params)}</td><td>${amt(x.in.end)}</td><td>${ri[i]}위</td><td>${amt(x.out.end)}</td><td>${ro[i]}위</td></tr>`).join(''); })()}
      </tbody></table></div><p class="note">두 구간 모두 초기 투자금 10,000,000으로 따로 계산합니다. 두 구간 순위가 다르면, 학습 구간 1위는 그 시기 시장에만 맞았던 결과일 수 있습니다.</p>`;
  }

  // KIT 08 손실 한도: 한도 도달 횟수, 한도 없음/있음의 MDD·최종 평가금액 비교, 두 평가금액 선.
  function renderLimit(d) {
    const L = d.limit, a = d.result.table.after, b = L.table.after;
    $('#limitBody').innerHTML = `
      <div class="metrics">
        <div class="metric"><span>손실 한도 도달</span><b>${L.hits.length}번</b><small>${L.hits.slice(0, 3).join(' · ')}${L.hits.length > 3 ? ' …' : ''}</small></div>
        <div class="metric"><span>MDD (한도 없음 → 있음)</span><b>${pct(a.mdd)} → ${pct(b.mdd)}</b></div>
        <div class="metric"><span>최종 평가금액 (한도 없음 → 있음)</span><b>${amt(a.end)} → ${amt(b.end)}</b></div>
      </div>
      <div class="chart"><canvas id="cLim" role="img" aria-label="손실 한도 유무별 평가금액"></canvas></div>
      <p class="note">${!L.hits.length ? '이 기간에는 손실 한도에 한 번도 닿지 않았습니다. '
        : L.alreadyOut === L.hits.length ? `손실 한도에 닿은 ${L.hits.length}번 모두 같은 날 전략에서도 매도 신호가 나와, 결과가 한도 없을 때와 같습니다. 한도 값이나 전략을 바꿔 비교해 보세요. `
        : L.alreadyOut ? `손실 한도에 닿은 ${L.hits.length}번 중 ${L.alreadyOut}번은 같은 날 전략에서도 매도 신호가 나왔습니다. ` : ''}한도 ${pct(L.limit, 0)}는 예시 값이며, 재매수한 시점의 평가금액부터 다시 계산합니다.</p>`;
    draw('cLim', { type: 'line', data: { labels: d.result.dates, datasets: [
      line(`손실 한도 ${pct(L.limit, 0)}`, L.net, css('--s1'), { borderWidth: 2.4 }), line('한도 없음', d.result.net, css('--s3'), { borderDash: [5, 4] }),
    ] } });
  }

  // KIT 09–10 백테스트 검증: 검사 6개의 통과 여부. 하나라도 '멈춤'이면 결과 숫자를 믿으면 안 됩니다.
  function renderChecks(d) {
    const pass = d.checks.filter(c => c.passed).length;
    $('#checksBody').innerHTML = `<p class="note" style="margin:0 0 12px"><span class="pill ${pass === d.checks.length ? 'ok' : 'risk'}">${pass} / ${d.checks.length} 통과</span></p>
      <ul class="checks">${d.checks.map(c => `<li><span class="mk ${c.passed ? '' : 'x'}" aria-hidden="true">${c.passed ? '✓' : '!'}</span>
        <div><b>${esc(c.name)}</b><br><small>${esc(c.detail)}</small></div><span class="pill ${c.passed ? 'ok' : 'risk'}">${c.passed ? '통과' : '멈춤'}</span></li>`).join('')}</ul>`;
  }

  /* ---------- ledger ---------- */
  // KIT 12 모의투자 일지: 기록 목록을 불러와 표로 그립니다(최근 종가와 기록 이후 수익률 포함).
  async function loadLedger() {
    const rows = await api('/api/ledger').catch(() => []);
    if (!rows.length) { $('#ledgerBody').innerHTML = '<p class="empty">기록한 신호가 없습니다. 백테스트를 실행한 뒤 위 버튼으로 기록해 보세요.</p>'; return; }
    $('#ledgerBody').innerHTML = `<div class="scroll"><table class="tbl"><thead><tr><th>기록일</th><th>종목</th><th>전략</th><th>신호일 종가</th><th>신호</th><th>최근 종가</th><th>이후 수익률</th><th></th></tr></thead><tbody>
      ${rows.map(r => `<tr><td>${esc(r.created_at)}</td><td><b>${esc(r.ticker)}</b></td><td>${esc(ruleNames[r.rule] || r.rule)} ${esc(Object.values(r.params).join('/'))}일</td>
        <td>${esc(r.signal_date)} · ${r.close.toLocaleString('ko-KR', { maximumFractionDigits: 2 })}</td><td>${r.exposure ? '보유' : '현금'}</td>
        <td>${r.lastClose == null ? '—' : esc(r.lastDate) + ' · ' + r.lastClose.toLocaleString('ko-KR', { maximumFractionDigits: 2 })}</td>
        <td>${r.exposure ? pct(r.change, 2) : '현금 (0%)'}</td><td><button class="link" data-del="${r.id}">지우기</button></td></tr>`).join('')}
      </tbody></table></div><p class="note">일지는 로컬에만 저장됩니다. 실제 주문은 나가지 않습니다.</p>`;
  }
  // [지우기] 버튼: 표의 버튼마다 따로 연결하지 않고 표 전체에서 한 번에 받습니다(이벤트 위임).
  $('#ledgerBody').addEventListener('click', async e => {
    const id = e.target.dataset.del; if (!id) return;
    await api('/api/ledger/' + id, { method: 'DELETE' }); loadLedger();
  });
  // [지금 신호 기록하기]: 지금 입력한 종목·전략으로 최근 종가 기준 신호를 일지에 적습니다.
  $('#ledgerAdd').addEventListener('click', async () => {
    const q = req();
    await api('/api/ledger', { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ ticker: q.ticker, rule: q.rule, params: q.params, cost: q.cost }) }).catch(err => status(esc(err.message), true));
    loadLedger();
  });

  /* ---------- rail ---------- */
  // 왼쪽 단계 목록: 화면 가운데쯤에 보이는 섹션 이름을 굵게 표시합니다(IntersectionObserver = 화면에 들어온 요소 감지).
  const links = [...document.querySelectorAll('#rail a')];
  const io = new IntersectionObserver(es => es.forEach(e => {
    if (e.isIntersecting) links.forEach(a => a.classList.toggle('on', a.getAttribute('href') === '#' + e.target.id));
  }), { rootMargin: '-40% 0px -55% 0px' });
  document.querySelectorAll('main .card').forEach(s => io.observe(s));

  /* ---------- boot ---------- */
  // 처음 열릴 때: 서버에서 전략 목록을 받아 선택칸을 채우고, 설정값 입력칸과 일지를 그립니다.
  (async () => {
    meta = await api('/api/meta');
    $('#rule').innerHTML = Object.entries(meta.rules).map(([k, v]) => `<option value="${k}">${esc(v.label)}</option>`).join('');
    $('#rule').addEventListener('change', paramInputs); paramInputs();
    loadLedger();
  })().catch(err => status(esc(err.message), true));
})();
