/* Core: all model code for the Arbiter research-agenda site. No DOM code, no libraries.
   Everything here is illustrative. Inputs and defaults are synthetic or placeholders. */
(function (root) {
  'use strict';

  /* ---------- seeded random numbers ---------- */
  function rng(seed) {
    let a = (seed >>> 0) || 1;
    const u = function () {
      a = (a + 0x6D2B79F5) >>> 0;
      let t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
    u.normal = function () {
      let x = 0, y = 0;
      while (x === 0) x = u();
      y = u();
      return Math.sqrt(-2 * Math.log(x)) * Math.cos(2 * Math.PI * y);
    };
    return u;
  }

  /* ---------- 1. valid-case check (3zen applied to a dispute) ---------- */
  // Street Math thresholds: under 22 pass, 22 to 26 pray, over 26 pursue.
  function zen(sense, cents, scents) {
    const c = v => Math.max(0, Math.min(10, +v || 0));
    const s = c(sense), n = c(cents), x = c(scents), total = s + n + x;
    const action = total < 22 ? 'Pass' : total <= 26 ? 'Pray' : 'Pursue';
    const say = {
      Pass: 'The case does not clear the bar yet. That says nothing about whether you were wronged.',
      Pray: 'There is something here. Gather more facts and numbers before you commit.',
      Pursue: 'Your friend would say you have a valid case. The three tests agree.'
    }[action];
    return { sense: s, cents: n, scents: x, total, action, say };
  }

  /* ---------- 2. default logic (the general-case-with-exceptions shape that Catala encodes) ---------- */
  // A rule applies when its condition holds and no applicable rule overrides it.
  // Two applicable rules with no override relation between them are a conflict.
  function resolve(rules, input) {
    const applicable = rules.filter(r => r.when(input));
    const live = applicable.filter(r => !applicable.some(o => o !== r && (o.overrides || []).includes(r.id)));
    if (live.length === 0) return { ok: false, error: 'No rule applies.', applicable: applicable.map(r => r.id), live: [] };
    if (live.length > 1) return { ok: false, error: 'Conflict: ' + live.map(r => r.id).join(' and ') + ' both apply with no priority between them.', applicable: applicable.map(r => r.id), live: live.map(r => r.id) };
    const r = live[0];
    return { ok: true, value: r.value(input), by: r.id, text: r.text, applicable: applicable.map(r2 => r2.id), live: [r.id] };
  }

  // Fictional late-fee rule. Not real law.
  const LATE_FEE_RULES = [
    { id: 'R1', text: 'General case: a payment after the due date owes a fee of 5% of rent.',
      when: i => i.daysLate > 0, value: i => 0.05 * i.rent },
    { id: 'R2', text: 'Exception to R1: within the 5-day grace period, no fee.',
      when: i => i.daysLate > 0 && i.daysLate <= 5, value: () => 0, overrides: ['R1'] },
    { id: 'R3', text: 'Exception to R2: a tenant with a late payment in the last 12 months gets no grace period.',
      when: i => i.daysLate > 0 && i.daysLate <= 5 && i.priorLate, value: i => 0.05 * i.rent, overrides: ['R2'] }
  ];
  // The cap is a plain post-step (a limit on any result), not a competing rule.
  function lateFee(input) {
    const r = resolve(LATE_FEE_RULES, input);
    if (!r.ok) return r;
    const capped = input.cap > 0 && r.value > input.cap;
    return Object.assign(r, { raw: r.value, value: capped ? input.cap : r.value, capped });
  }

  /* ---------- 3. thread of intent in meaning space ---------- */
  const add = (a, b) => a.map((x, i) => x + b[i]);
  const sub = (a, b) => a.map((x, i) => x - b[i]);
  const mul = (a, k) => a.map(x => x * k);
  const dot = (a, b) => a.reduce((s, x, i) => s + x * b[i], 0);
  const norm = a => Math.sqrt(dot(a, a));
  const zero = n => new Array(n).fill(0);

  // unit vectors perpendicular to s (3-D only; used to build and to measure the corkscrew)
  function perpBasis(s) {
    const u = mul(s, 1 / (norm(s) || 1));
    const t = Math.abs(u[0]) < 0.9 ? [1, 0, 0] : [0, 1, 0];
    let e1 = sub(t, mul(u, dot(t, u)));
    e1 = mul(e1, 1 / norm(e1));
    const e2 = [u[1] * e1[2] - u[2] * e1[1], u[2] * e1[0] - u[0] * e1[2], u[0] * e1[1] - u[1] * e1[0]];
    return { u, e1, e2 };
  }

  // kind: straight | corkscrew | orthogonal | stepback. Axes are logos, pathos, ethos. All threads end at the same S.
  function makeThread(kind, n, amp) {
    n = Math.max(4, Math.min(40, Math.round(n || 12)));
    amp = Math.max(0, Math.min(3, amp == null ? 1 : amp));
    const S = [6, 4, 5];
    const { e1, e2 } = perpBasis(S);
    const L = norm(S), base = mul(S, 1 / n), v = [];
    for (let k = 0; k < n; k++) {
      let step = base.slice();
      if (kind === 'corkscrew') {
        const turns = 2, th = 2 * Math.PI * turns * (k + 0.5) / n;
        const sw = L / n * amp * 1.5;
        step = add(step, add(mul(e1, sw * Math.cos(th)), mul(e2, sw * Math.sin(th))));
        // the perturbations sum to zero over whole turns; enforce it for odd sampling
      } else if (kind === 'orthogonal') {
        const sw = L / n * amp * 1.5;
        step = add(step, mul(e1, k < n / 2 ? sw : -sw));
      } else if (kind === 'stepback') {
        const m = Math.ceil(n * 0.5), ov = amp * 0.6;
        step = k < m ? mul(S, (1 + ov) / m) : mul(S, -ov / (n - m));
      }
      v.push(step);
    }
    // remove drift so every thread ends exactly at S (the same stated end)
    const tot = v.reduce((a, b) => add(a, b), zero(3));
    const fix = mul(sub(S, tot), 1 / n);
    return v.map(x => add(x, fix));
  }

  function threadMetrics(v) {
    const d = v[0].length;
    const S = v.reduce((a, b) => add(a, b), zero(d));
    const Sn = norm(S);
    const u = mul(S, 1 / (Sn || 1));
    const path = v.reduce((s, x) => s + norm(x), 0);
    let P = zero(d);
    const dev = [], prog = [], veer = [];
    let rot = 0, prev = null;
    const basis = d === 3 ? perpBasis(S) : null;
    v.forEach(x => {
      P = add(P, x);
      const along = dot(P, u), perp = sub(P, mul(u, along));
      prog.push(along / (Sn || 1));
      dev.push(norm(perp));
      const cos = dot(x, u) / ((norm(x) * 1) || 1);
      const ang = Math.acos(Math.max(-1, Math.min(1, cos))) * 180 / Math.PI;
      veer.push({ angle: ang, cls: ang <= 45 ? 'forward' : ang <= 135 ? 'orthogonal' : 'reverse' });
      // corkscrew score: how far the sideways part of each move turns around the straight shot
      const sv = sub(x, mul(u, dot(x, u)));
      if (basis && norm(sv) > 1e-9) {
        const phi = Math.atan2(dot(sv, basis.e2), dot(sv, basis.e1));
        if (prev != null) { let dphi = phi - prev; while (dphi > Math.PI) dphi -= 2 * Math.PI; while (dphi < -Math.PI) dphi += 2 * Math.PI; if (Math.abs(dphi) < 2.5) rot += dphi; }
        prev = phi;
      }
    });
    const counts = { forward: 0, orthogonal: 0, reverse: 0 };
    veer.forEach(w => counts[w.cls]++);
    return {
      summary: S, straight: Sn, path,
      tortuosity: Sn ? path / Sn : NaN,
      maxDev: Math.max(...dev), meanDev: dev.reduce((a, b) => a + b, 0) / dev.length,
      turns: Math.abs(rot) / (2 * Math.PI),
      dev, prog, veer, counts
    };
  }

  /* ---------- 4. statecraft moves (IDEA codes and Goldstein scores from state.riskrunners.com/js/moves.js) ---------- */
  const MOVES = [
    ['Yield', '01', 5.0, 'Concede a point, stipulate, withdraw a claim', 'Costs leverage, buys credibility'],
    ['Consult', '03', 4.0, 'Meet and confer, pre-suit discussion', 'Required before many motions'],
    ['Endorse', '04', 3.5, 'Adopt the other side\u2019s framing on a point, join a filing', 'Low cost'],
    ['Promise', '05', 4.5, 'Undertaking, consent-decree term, future performance', 'A broken promise is priced as reputation loss'],
    ['Grant', '06', 6.0, 'Waive a defense, grant an extension, give access', ''],
    ['Reward', '07', 7.0, 'Cooperation credit, settlement discount', 'Reinforces cooperation'],
    ['Agree', '08', 6.5, 'Stipulation, settlement agreement', 'Terminal move'],
    ['Cooperate', '30', 7.5, 'Joint expert, shared discovery, joint motion', ''],
    ['Propose', '10', 2.5, 'Settlement offer, proposed order', 'Sets the anchor'],
    ['Negotiate', '54', 4.0, 'Mediation, structured settlement talks', ''],
    ['Reject', '11', -4.0, 'Reject an offer, oppose a motion', ''],
    ['Accuse', '12', -5.0, 'Allege breach, fraud or negligence', 'Opens the claim'],
    ['Demand', '15', -6.0, 'Demand letter, request for injunctive relief', ''],
    ['Warn', '16', -4.0, 'Cease-and-desist, preservation notice', ''],
    ['Threaten', '17', -7.0, 'Threat to sue or to seek sanctions', 'Bounded by professional ethics rules, which vary by state'],
    ['Demonstrate', '18', -3.0, 'Signal strength: retain heavy counsel, file early, publicize', ''],
    ['Investigate', '33', -2.0, 'Discovery, due diligence, subpoena', ''],
    ['Sanction', '19', -6.5, 'Motion for sanctions, fee shifting', ''],
    ['Expel', '20', -7.0, 'Motion to strike, exclude evidence, disqualify', ''],
    ['Seize', '21', -9.0, 'Attachment, garnishment, lien', ''],
    ['Force', '22', -10.0, 'Enforce a judgment, contempt', 'Last resort']
  ].map(r => ({ name: r[0], code: r[1], g: r[2], legal: r[3], note: r[4] }));

  /* ---------- 5. bargaining range by Monte Carlo ---------- */
  // Plaintiff claims D. Trial: wins with probability p; award is lognormal around D with relative spread sd.
  // Each side pays its own cost c; "dispute temperature" t (0 to 100) scales both costs by (1 + t/100).
  function bargain(o, seed) {
    const n = Math.max(200, Math.min(100000, Math.round(o.n || 5000)));
    const r = rng(seed == null ? 7 : seed);
    const heat = 1 + Math.max(0, Math.min(100, o.temp || 0)) / 100;
    const cp = (o.costP || 0) * heat, cd = (o.costD || 0) * heat;
    const s = Math.max(0, o.sd || 0), mu = -0.5 * s * s;
    const pnet = [];
    let wins = 0, sumAward = 0;
    for (let i = 0; i < n; i++) {
      const win = r() < o.p;
      const award = win ? o.claim * Math.exp(mu + s * r.normal()) : 0;
      if (win) { wins++; sumAward += award; }
      pnet.push(award - cp);
    }
    pnet.sort((a, b) => a - b);
    const q = f => pnet[Math.min(n - 1, Math.max(0, Math.floor(f * n)))];
    const meanAward = sumAward / n;               // E[award], zero when the plaintiff loses
    const evP = meanAward - cp;                  // plaintiff's expected net of trial
    const evD = -(meanAward + cd);               // defendant's expected net of trial
    const low = meanAward - cp, high = meanAward + cd; // payment from D to P that beats trial for both
    return { n, winRate: wins / n, meanAward, evP, evD, zoneLow: low, zoneHigh: high, zoneWidth: high - low, costP: cp, costD: cd,
      p5: q(0.05), p50: q(0.5), p95: q(0.95), pnet };
  }

  function histogram(vals, bins) {
    const lo = Math.min(...vals), hi = Math.max(...vals), w = (hi - lo) / bins || 1;
    const h = new Array(bins).fill(0);
    vals.forEach(v => { h[Math.min(bins - 1, Math.floor((v - lo) / w))]++; });
    return { lo, hi, w, h };
  }

  /* ---------- 6. backtest scoring ---------- */
  function parseRows(text) {
    const rows = [], errs = [];
    String(text || '').split(/\r?\n/).forEach((line, i) => {
      const t = line.trim();
      if (!t || t[0] === '#') return;
      const f = t.split(',').map(x => x.trim());
      if (f[0].toLowerCase() === 'jurisdiction') return;
      const p = parseFloat(f[1]), y = parseInt(f[2], 10);
      if (f.length < 3 || !f[0] || !(p >= 0 && p <= 1) || !(y === 0 || y === 1)) { errs.push('Line ' + (i + 1) + ': expected jurisdiction,p,outcome with p in [0,1] and outcome 0 or 1'); return; }
      rows.push({ j: f[0], p, y });
    });
    return { rows, errs };
  }

  function scoreSet(rows) {
    const n = rows.length;
    if (!n) return null;
    const eps = 1e-6, base = rows.reduce((s, r) => s + r.y, 0) / n;
    let brier = 0, ll = 0, correct = 0, brierBase = 0;
    rows.forEach(r => {
      brier += (r.p - r.y) ** 2;
      brierBase += (base - r.y) ** 2;
      const p = Math.min(1 - eps, Math.max(eps, r.p));
      ll += -(r.y * Math.log(p) + (1 - r.y) * Math.log(1 - p));
      if ((r.p >= 0.5) === (r.y === 1)) correct++;
    });
    brier /= n; brierBase /= n; ll /= n;
    return { n, base, brier, brierBase, skill: brierBase > 0 ? 1 - brier / brierBase : NaN, logloss: ll, acc: correct / n, accBase: Math.max(base, 1 - base) };
  }

  function calibration(rows, k) {
    k = k || 5;
    const bins = Array.from({ length: k }, (_, i) => ({ lo: i / k, hi: (i + 1) / k, n: 0, sp: 0, sy: 0 }));
    rows.forEach(r => { const b = bins[Math.min(k - 1, Math.floor(r.p * k))]; b.n++; b.sp += r.p; b.sy += r.y; });
    return bins.map(b => ({ lo: b.lo, hi: b.hi, n: b.n, meanP: b.n ? b.sp / b.n : null, freq: b.n ? b.sy / b.n : null }));
  }

  function byJurisdiction(rows) {
    const names = [...new Set(rows.map(r => r.j))];
    const per = names.map(j => Object.assign({ j }, scoreSet(rows.filter(r => r.j === j))));
    // leave-one-out view: pooled score of everyone else, to compare with the held-out system
    const loo = names.map(j => {
      const rest = scoreSet(rows.filter(r => r.j !== j));
      const own = scoreSet(rows.filter(r => r.j === j));
      return { j, heldOut: own.brier, others: rest ? rest.brier : NaN, gap: rest ? own.brier - rest.brier : NaN };
    });
    return { per, loo };
  }

  // synthetic forecasts: truth probability, forecast with noise, one system overconfident
  function sampleRows(seed) {
    const r = rng(seed || 11), out = [];
    const sys = [['US', 0, 30], ['UK', 0.0, 24], ['FR', 0.35, 20]];
    sys.forEach(([j, over, n]) => {
      for (let i = 0; i < n; i++) {
        const truth = 0.15 + 0.7 * r();
        const y = r() < truth ? 1 : 0;
        let p = truth + 0.12 * r.normal();
        p = 0.5 + (p - 0.5) * (1 + over * 1.6);
        p = Math.min(0.97, Math.max(0.03, p));
        out.push({ j, p: Math.round(p * 100) / 100, y });
      }
    });
    return out;
  }

  root.Core = { rng, zen, resolve, lateFee, LATE_FEE_RULES, makeThread, threadMetrics, MOVES, bargain, histogram,
    parseRows, scoreSet, calibration, byJurisdiction, sampleRows };
  if (typeof module !== 'undefined' && module.exports) module.exports = root.Core;
})(typeof window !== 'undefined' ? window : globalThis);
