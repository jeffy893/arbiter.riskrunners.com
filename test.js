// Run: node test.js
const C = require('./js/core.js');
let fails = 0;
const ok = (c, m) => { if (!c) { fails++; console.log('FAIL', m); } else console.log('ok  ', m); };
const near = (a, b, e = 1e-6) => Math.abs(a - b) <= e;

// valid-case check, Street Math thresholds
ok(C.zen(7, 7, 7).action === 'Pass' && C.zen(7, 7, 7).total === 21, 'zen 21 passes');
ok(C.zen(8, 8, 8).action === 'Pray', 'zen 24 prays');
ok(C.zen(9, 9, 9).action === 'Pursue', 'zen 27 pursues');
ok(C.zen(15, -3, 'x').total === 10, 'zen clamps to 0..10');

// default logic: general case, exception, exception to the exception
const base = { rent: 2000, daysLate: 10, priorLate: false, cap: 1000 };
ok(C.lateFee(base).by === 'R1' && C.lateFee(base).value === 100, 'late beyond grace: R1, fee 100');
ok(C.lateFee({ ...base, daysLate: 3 }).by === 'R2' && C.lateFee({ ...base, daysLate: 3 }).value === 0, 'in grace: R2, fee 0');
ok(C.lateFee({ ...base, daysLate: 3, priorLate: true }).by === 'R3', 'prior late: R3 beats R2');
ok(C.lateFee({ ...base, cap: 40 }).value === 40 && C.lateFee({ ...base, cap: 40 }).capped, 'cap limits the fee');
ok(!C.lateFee({ ...base, daysLate: 0 }).ok, 'not late: no rule applies');
const conflict = C.resolve([{ id: 'A', when: () => true, value: () => 1 }, { id: 'B', when: () => true, value: () => 2 }], {});
ok(!conflict.ok && /Conflict/.test(conflict.error), 'unordered rules conflict');

// thread of intent
['straight', 'corkscrew', 'orthogonal', 'stepback'].forEach(k => {
  const v = C.makeThread(k, 12, 1), m = C.threadMetrics(v);
  ok(near(m.summary[0], 6, 1e-9) && near(m.summary[1], 4, 1e-9) && near(m.summary[2], 5, 1e-9), k + ' thread ends at the stated end');
});
const st = C.threadMetrics(C.makeThread('straight', 12, 1));
ok(near(st.tortuosity, 1) && st.maxDev < 1e-9, 'straight shot: tortuosity 1, no deviation');
const cs = C.threadMetrics(C.makeThread('corkscrew', 12, 1));
ok(cs.tortuosity > 1.2 && cs.maxDev > 0.5 && cs.turns > 1.5, 'corkscrew: longer, deviates, turns about 2');
const sb = C.threadMetrics(C.makeThread('stepback', 12, 1));
ok(sb.counts.reverse > 0 && sb.maxDev < 1e-9 && sb.tortuosity > 1, 'step back: reverse moves, no sideways deviation');
const oz = C.threadMetrics(C.makeThread('orthogonal', 12, 1));
ok(oz.counts.orthogonal > 0 && oz.maxDev > 0.5, 'orthogonal veer: sideways moves');
const amp0 = C.threadMetrics(C.makeThread('corkscrew', 12, 0));
ok(near(amp0.tortuosity, 1), 'zero amplitude is a straight shot');

// order independence of the sum, order dependence of the path
const v = C.makeThread('orthogonal', 8, 1), vr = v.filter((_, i) => i % 2 === 0).concat(v.filter((_, i) => i % 2 === 1));
const a = C.threadMetrics(v), b = C.threadMetrics(vr);
ok(near(a.straight, b.straight, 1e-9), 'summary does not depend on order');
ok(Math.abs(a.meanDev - b.meanDev) > 1e-6 || Math.abs(a.maxDev - b.maxDev) > 1e-6, 'path does depend on order');

// bargaining range
const bo = { claim: 100000, p: 0.6, costP: 15000, costD: 20000, sd: 0.3, temp: 0, n: 20000 };
const br = C.bargain(bo, 3);
ok(near(br.winRate, 0.6, 0.02), 'win rate near p');
ok(near(br.meanAward, 60000, 3000), 'mean award near p times claim');
ok(near(br.zoneWidth, 35000, 1e-6), 'zone width equals the sum of costs');
ok(br.zoneLow < br.zoneHigh, 'zone is non-empty');
ok(C.bargain({ ...bo, temp: 100 }, 3).zoneWidth > br.zoneWidth * 1.9, 'dispute temperature widens the zone');
ok(C.bargain(bo, 3).p50 === C.bargain(bo, 3).p50, 'same seed, same result');

// backtest
const parsed = C.parseRows('jurisdiction,p,outcome\nUS,0.8,1\nUS,0.2,0\nUK,0.5,1\nbad line\nUK,1.4,1');
ok(parsed.rows.length === 3 && parsed.errs.length === 2, 'parser keeps good rows and reports bad ones');
const perfect = C.scoreSet([{ j: 'A', p: 1, y: 1 }, { j: 'A', p: 0, y: 0 }]);
ok(perfect.brier === 0 && perfect.acc === 1, 'perfect forecast: Brier 0');
const coin = C.scoreSet([{ j: 'A', p: 0.5, y: 1 }, { j: 'A', p: 0.5, y: 0 }]);
ok(near(coin.brier, 0.25) && near(coin.logloss, Math.log(2)), 'coin flip: Brier 0.25, log loss ln 2');
const samp = C.sampleRows(11), sc = C.scoreSet(samp);
ok(samp.length === 74 && sc.brier < 0.3, 'sample set has 74 rows and a sane Brier');
const per = C.byJurisdiction(samp);
ok(per.per.length === 3 && per.loo.length === 3, 'per-jurisdiction and leave-one-out views');
const cal = C.calibration(samp, 5);
ok(cal.reduce((s, x) => s + x.n, 0) === samp.length, 'calibration bins cover every row');

console.log(fails ? fails + ' FAILED' : 'all passed');
process.exit(fails ? 1 : 0);
