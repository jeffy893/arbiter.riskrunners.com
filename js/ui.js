/* UI layer: reads inputs, calls Core, draws SVG charts and tables. No libraries. */
(function () {
  'use strict';
  const C = window.Core;
  const $ = id => document.getElementById(id);
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const f = (x, d = 2) => (x == null || isNaN(x)) ? '–' : Number(x).toFixed(d);
  const money = x => (x < 0 ? '-$' : '$') + Math.abs(Math.round(x)).toLocaleString('en-US');
  const COL = { red: '#8a1c2b', blue: '#1f4e79', green: '#2e7d32', grey: '#777', orange: '#d9822b' };
  const card = (v, l, cls) => `<div class="card ${cls || ''}"><b>${v}</b><span>${esc(l)}</span></div>`;

  /* ---------- tabs ---------- */
  const tabs = [...document.querySelectorAll('#tabs button')];
  function show(id) {
    document.querySelectorAll('.tab').forEach(s => s.classList.toggle('on', s.id === id));
    tabs.forEach(b => b.classList.toggle('on', b.dataset.tab === id));
    const on = tabs.find(b => b.dataset.tab === id);
    if (on && on.scrollIntoView) on.scrollIntoView({ block: 'nearest', inline: 'center' });
    window.scrollTo(0, 0);
  }
  tabs.forEach(b => b.addEventListener('click', () => show(b.dataset.tab)));
  document.querySelectorAll('[data-go]').forEach(a => a.addEventListener('click', e => { e.preventDefault(); show(a.dataset.go); }));

  /* ---------- small SVG chart ---------- */
  function niceStep(span, n) {
    const raw = span / n, p = Math.pow(10, Math.floor(Math.log10(raw))), m = raw / p;
    return (m < 1.5 ? 1 : m < 3 ? 2 : m < 7 ? 5 : 10) * p;
  }
  function frame(o) {
    const narrow = window.innerWidth < 640, W = narrow ? 360 : 680, H = narrow ? 240 : 270, m = { l: 54, r: 14, t: 16, b: 44 };
    const x0 = o.xmin, x1 = o.xmax, y0 = o.ymin, y1 = o.ymax;
    const sx = x => m.l + (x - x0) / (x1 - x0) * (W - m.l - m.r), sy = y => H - m.b - (y - y0) / (y1 - y0) * (H - m.t - m.b);
    let g = '';
    const ty = niceStep(y1 - y0, 5), tx = niceStep(x1 - x0, narrow ? 4 : 6);
    for (let v = Math.ceil(y0 / ty) * ty; v <= y1 + 1e-9; v += ty) {
      g += `<line x1="${m.l}" x2="${W - m.r}" y1="${sy(v)}" y2="${sy(v)}" stroke="#e3e6ea"/><text x="${m.l - 6}" y="${sy(v) + 4}" text-anchor="end" font-size="11">${o.yfmt ? o.yfmt(v) : +v.toFixed(2)}</text>`;
    }
    for (let v = Math.ceil(x0 / tx) * tx; v <= x1 + 1e-9; v += tx) {
      g += `<line x1="${sx(v)}" x2="${sx(v)}" y1="${m.t}" y2="${H - m.b}" stroke="#eef0f3"/><text x="${sx(v)}" y="${H - m.b + 15}" text-anchor="middle" font-size="11">${o.xfmt ? o.xfmt(v) : +v.toFixed(2)}</text>`;
    }
    g += `<rect x="${m.l}" y="${m.t}" width="${W - m.l - m.r}" height="${H - m.t - m.b}" fill="none" stroke="#bfc5ce"/>`;
    g += `<text x="${(m.l + W - m.r) / 2}" y="${H - 6}" text-anchor="middle" font-size="12">${esc(o.xlabel || '')}</text>`;
    g += `<text transform="translate(13 ${(m.t + H - m.b) / 2}) rotate(-90)" text-anchor="middle" font-size="12">${esc(o.ylabel || '')}</text>`;
    return { W, H, m, sx, sy, g };
  }
  function wrapSvg(F, inner, cap, alt) {
    return `<svg viewBox="0 0 ${F.W} ${F.H}" role="img" aria-label="${esc(alt || '')}">${F.g}${inner}</svg>${cap ? `<div class="cap">${esc(cap)}</div>` : ''}`;
  }

  /* ---------- overview: valid-case check ---------- */
  function drawZen() {
    ['z1', 'z2', 'z3'].forEach(id => { $(id + 'o').textContent = $(id).value; });
    const z = C.zen($('z1').value, $('z2').value, $('z3').value);
    $('zout').innerHTML = `<div class="verdict ${z.action.toLowerCase()}"><b>${z.action} · ${z.total} of 30</b><span>${esc(z.say)}</span></div>`;
  }
  ['z1', 'z2', 'z3'].forEach(id => $(id).addEventListener('input', drawZen));
  drawZen();

  /* ---------- step 2: default-logic rule ---------- */
  function drawRule() {
    const i = { rent: parseFloat($('r_rent').value) || 0, daysLate: parseFloat($('r_days').value) || 0, priorLate: $('r_prior').checked, cap: parseFloat($('r_cap').value) || 0 };
    const r = C.lateFee(i);
    const live = new Set(r.live || []), app = new Set(r.applicable || []);
    const list = C.LATE_FEE_RULES.map(x => {
      const cls = live.has(x.id) ? 'live' : app.has(x.id) ? 'dead' : '';
      const tag = live.has(x.id) ? ' (wins)' : app.has(x.id) ? ' (applies, but overridden)' : ' (does not apply)';
      return `<li class="${cls}">${esc(x.id)}: ${esc(x.text)}${tag}</li>`;
    }).join('');
    let res;
    if (!r.ok) res = `<div class="verdict pass"><b>${r.error.indexOf('No rule') === 0 ? 'No fee owed' : 'Rule conflict'}</b><span>${esc(r.error)}</span></div>`;
    else res = `<div class="verdict ${r.value > 0 ? 'pray' : 'pursue'}"><b>Fee: ${money(r.value)}</b><span>Decided by ${esc(r.by)}${r.capped ? '. The ' + money(r.raw) + ' result was limited by the ' + money(i.cap) + ' cap.' : '.'}</span></div>`;
    $('r_out').innerHTML = `<ol class="trace">${list}</ol>${res}`;
  }
  ['r_rent', 'r_days', 'r_cap', 'r_prior'].forEach(id => $(id).addEventListener('input', drawRule));
  drawRule();

  /* ---------- step 3: thread of intent ---------- */
  function drawThread() {
    $('m_ampo').textContent = $('m_amp').value;
    const kind = $('m_kind').value, n = parseInt($('m_n').value, 10) || 14, amp = parseFloat($('m_amp').value);
    const v = C.makeThread(kind, n, amp), m = C.threadMetrics(v);
    const straight = C.threadMetrics(C.makeThread('straight', n, 1));
    $('m_cards').innerHTML = `<div class="cards">${card(f(m.tortuosity), 'tortuosity (1.00 = straight)', m.tortuosity > 1.5 ? 'bad' : '')}${card(f(m.maxDev), 'largest sideways deviation')}${card(f(m.turns, 1), 'turns around the straight shot')}${card(m.counts.reverse, 'reverse moves', m.counts.reverse ? 'bad' : '')}</div>`;
    const ymax = Math.max(1, m.maxDev * 1.15);
    const F = frame({ xmin: 0, xmax: 1, ymin: 0, ymax, xlabel: 'progress along the straight shot', ylabel: 'sideways deviation', xfmt: x => Math.round(x * 100) + '%' });
    const pts = [[0, 0], ...m.prog.map((p, k) => [p, m.dev[k]])];
    const path = pts.map((p, k) => (k ? 'L' : 'M') + F.sx(p[0]).toFixed(1) + ' ' + F.sy(p[1]).toFixed(1)).join(' ');
    let inner = `<line x1="${F.sx(0)}" x2="${F.sx(1)}" y1="${F.sy(0)}" y2="${F.sy(0)}" stroke="${COL.green}" stroke-width="2" stroke-dasharray="5 4"/>`;
    inner += `<path d="${path}" fill="none" stroke="${COL.red}" stroke-width="2.2"/>`;
    inner += pts.map(p => `<circle cx="${F.sx(p[0]).toFixed(1)}" cy="${F.sy(p[1]).toFixed(1)}" r="3" fill="${COL.red}"/>`).join('');
    inner += `<text x="${F.sx(0.02)}" y="${F.sy(0) - 6}" font-size="11" fill="${COL.green}">straight shot</text>`;
    $('m_chart').innerHTML = wrapSvg(F, inner, 'Listener position after each sentence. Same stated end for every shape.', 'Deviation from the straight shot by progress');
    const names = { forward: 'Forward (within 45° of the end)', orthogonal: 'Sideways (45° to 135°)', reverse: 'Reverse (beyond 135°)' };
    const rows = ['forward', 'orthogonal', 'reverse'].map(k => `<tr><td>${names[k]}</td><td class="n">${m.counts[k]}</td></tr>`).join('');
    const extra = `<tr><td>Path length vs straight shot</td><td class="n">${f(m.path)} vs ${f(straight.straight)}</td></tr>`;
    $('m_tbl').innerHTML = `<div class="tscroll"><table class="plain compact"><tr><th>Sentence moves, by direction</th><th class="n">Count</th></tr>${rows}${extra}</table></div>`;
  }
  ['m_kind', 'm_n', 'm_amp'].forEach(id => $(id).addEventListener('input', drawThread));
  drawThread();

  /* ---------- step 4: moves ---------- */
  function drawMoves() {
    const q = $('mv_f').value.trim().toLowerCase(), s = $('mv_s').value;
    const rows = C.MOVES.filter(x => (s === 'all' || (s === 'coop' ? x.g > 0 : x.g < 0)) && (!q || (x.name + ' ' + x.legal + ' ' + x.note).toLowerCase().includes(q)));
    $('mv_body').innerHTML = rows.length ? rows.map(x => `<tr><td>${esc(x.name)}</td><td>${esc(x.code)}</td><td class="n ${x.g > 0 ? 'pos' : 'neg'}">${x.g > 0 ? '+' : ''}${x.g.toFixed(1)}</td><td>${esc(x.legal)}</td><td>${esc(x.note)}</td></tr>`).join('') : '<tr><td colspan="5">No move matches.</td></tr>';
  }
  $('mv_f').addEventListener('input', drawMoves);
  $('mv_s').addEventListener('input', drawMoves);
  drawMoves();

  /* ---------- step 5: bargaining ---------- */
  function drawBargain() {
    const o = { claim: parseFloat($('b_claim').value) || 0, p: Math.min(1, Math.max(0, parseFloat($('b_p').value) || 0)), costP: parseFloat($('b_cp').value) || 0, costD: parseFloat($('b_cd').value) || 0, sd: parseFloat($('b_sd').value) || 0, temp: parseFloat($('b_t').value) || 0, n: parseInt($('b_n').value, 10) || 5000 };
    const r = C.bargain(o, 7);
    const empty = r.zoneLow > r.zoneHigh;
    $('b_cards').innerHTML = `<div class="cards">${card(Math.round(r.winRate * 100) + '%', 'simulated plaintiff win rate')}${card(money(r.evP), 'plaintiff expected net at trial', r.evP < 0 ? 'bad' : 'good')}${card(money(r.evD), 'defendant expected net at trial', 'bad')}${card(money(r.zoneLow) + ' to ' + money(r.zoneHigh), 'settlement zone (D pays P)')}${card(money(r.zoneWidth), 'zone width = both sides\u2019 costs')}${card(money(r.p5) + ' / ' + money(r.p95), 'plaintiff net, 5th and 95th percentile')}</div>` + (empty ? '<div class="callout bad"><b>No zone</b>The expected-value zone is empty. Settlement is not better for both.</div>' : '');
    const H = C.histogram(r.pnet, 30);
    const ymax = Math.max(...H.h) * 1.08 || 1;
    const F = frame({ xmin: H.lo, xmax: H.hi, ymin: 0, ymax, xlabel: 'plaintiff net result at trial ($)', ylabel: 'runs', xfmt: x => (x < 0 ? '-' : '') + '$' + Math.round(Math.abs(x) / 1000) + 'k', yfmt: y => Math.round(y) });
    let inner = H.h.map((c, i) => `<rect x="${F.sx(H.lo + i * H.w).toFixed(1)}" y="${F.sy(c).toFixed(1)}" width="${Math.max(1, F.sx(H.lo + (i + 1) * H.w) - F.sx(H.lo + i * H.w) - 1).toFixed(1)}" height="${(F.sy(0) - F.sy(c)).toFixed(1)}" fill="${COL.blue}" opacity=".75"/>`).join('');
    const clamp = x => Math.min(H.hi, Math.max(H.lo, x));
    inner += `<line x1="${F.sx(clamp(r.evP))}" x2="${F.sx(clamp(r.evP))}" y1="${F.m.t}" y2="${F.sy(0)}" stroke="${COL.red}" stroke-width="2" stroke-dasharray="5 4"/>`;
    $('b_chart').innerHTML = wrapSvg(F, inner, 'Dashed line: plaintiff expected net. Net = award minus own cost.', 'Histogram of plaintiff net result');
  }
  $('b_run').addEventListener('click', drawBargain);
  ['b_claim', 'b_p', 'b_cp', 'b_cd', 'b_sd', 'b_t', 'b_n'].forEach(id => $(id).addEventListener('change', drawBargain));
  drawBargain();

  /* ---------- step 6: backtest ---------- */
  const toText = rows => 'jurisdiction,probability,outcome\n' + rows.map(r => r.j + ',' + r.p + ',' + r.y).join('\n');
  function drawBacktest() {
    const { rows, errs } = C.parseRows($('bt_data').value);
    $('bt_msg').innerHTML = errs.length ? `<div class="callout bad"><b>Check the input</b><ul>${errs.slice(0, 5).map(e => `<li>${esc(e)}</li>`).join('')}</ul></div>` : '';
    const s = C.scoreSet(rows);
    if (!s) { $('bt_cards').innerHTML = ''; $('bt_chart').innerHTML = ''; $('bt_tbl').innerHTML = '<p class="err">No valid rows.</p>'; return; }
    $('bt_cards').innerHTML = `<div class="cards">${card(s.n, 'cases')}${card(f(s.brier, 3), 'Brier score (lower is better)', s.brier < s.brierBase ? 'good' : 'bad')}${card(f(s.brierBase, 3), 'Brier if always the base rate')}${card(f(s.skill, 2), 'skill vs base rate', s.skill > 0 ? 'good' : 'bad')}${card(f(s.logloss, 3), 'log loss')}${card(Math.round(s.acc * 100) + '%', 'accuracy (base ' + Math.round(s.accBase * 100) + '%)')}</div>`;
    const cal = C.calibration(rows, 5);
    const F = frame({ xmin: 0, xmax: 1, ymin: 0, ymax: 1, xlabel: 'forecast probability', ylabel: 'observed frequency', xfmt: x => Math.round(x * 100) + '%', yfmt: y => Math.round(y * 100) + '%' });
    let inner = `<line x1="${F.sx(0)}" y1="${F.sy(0)}" x2="${F.sx(1)}" y2="${F.sy(1)}" stroke="${COL.green}" stroke-dasharray="5 4" stroke-width="2"/>`;
    const pts = cal.filter(b => b.n);
    inner += `<path d="${pts.map((b, k) => (k ? 'L' : 'M') + F.sx(b.meanP).toFixed(1) + ' ' + F.sy(b.freq).toFixed(1)).join(' ')}" fill="none" stroke="${COL.red}" stroke-width="2"/>`;
    inner += pts.map(b => `<circle cx="${F.sx(b.meanP).toFixed(1)}" cy="${F.sy(b.freq).toFixed(1)}" r="${(3 + Math.min(6, b.n / 6)).toFixed(1)}" fill="${COL.red}" opacity=".8"/>`).join('');
    $('bt_chart').innerHTML = wrapSvg(F, inner, 'Dot size grows with the number of cases in the bin. Dashed line is perfect calibration.', 'Calibration curve');
    const J = C.byJurisdiction(rows);
    const trs = J.per.map((p, i) => `<tr class="${J.loo[i].gap > 0.03 ? 'hi' : ''}"><td>${esc(p.j)}</td><td class="n">${p.n}</td><td class="n">${f(p.brier, 3)}</td><td class="n">${f(p.skill, 2)}</td><td class="n">${f(J.loo[i].others, 3)}</td><td class="n">${J.loo[i].gap > 0 ? '+' : ''}${f(J.loo[i].gap, 3)}</td></tr>`).join('');
    $('bt_tbl').innerHTML = `<div class="tscroll"><table class="compact"><tr><th>Jurisdiction</th><th class="n">Cases</th><th class="n">Brier</th><th class="n">Skill</th><th class="n">Others\u2019 Brier</th><th class="n">Gap</th></tr>${trs}</table></div>`;
  }
  $('bt_data').value = toText(C.sampleRows(11));
  $('bt_run').addEventListener('click', drawBacktest);
  $('bt_sample').addEventListener('click', () => { $('bt_data').value = toText(C.sampleRows(11)); drawBacktest(); });
  drawBacktest();

  const h0 = location.hash.slice(1);
  if (h0 && tabs.some(b => b.dataset.tab === h0)) show(h0);

  window.addEventListener('resize', (function () { let t; return function () { clearTimeout(t); t = setTimeout(() => { drawThread(); drawBargain(); drawBacktest(); }, 200); }; })());
})();
