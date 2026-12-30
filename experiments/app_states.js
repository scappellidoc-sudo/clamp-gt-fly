// Sugar sensitivity of the published app in the states of Figure 3b.
//
// Opens app/clamp_live in headless Chromium, sets each state with the page's own
// controls, and reads the live S50 and sensitivity the page shows. The page uses
// 4 trials per point with fixed seeds, so that reading repeats exactly. To show
// how much it depends on those seeds, the same curve is then run BLOCKS times
// with other seeds, 4 trials each.
//
// Usage: python -m http.server 8765 --directory app/clamp_live &
//        node experiments/app_states.js > benchmarks/calib/app_states.csv
const { chromium } = require('playwright');
const BLOCKS = 20;
const STATES = {
  fed: {}, clamp_insulin: { preset: 'Euglycaemic hyperinsulinaemic' }, starved_24h: { fast: 24 },
  diet_7d: { days: 7 }, starved_24h_diet_7d: { fast: 24, days: 7 },
  starved_22h: { fast: 22 }, starved_22h_diet_7d: { fast: 22, days: 7 }, // the fast of May 2019, Fig. S1E
};
(async () => {
  const b = await chromium.launch();
  console.log('state,dilp_x,s50_page_hz,sensitivity_page,s50_blocks_mean,s50_blocks_sd,sens_blocks_mean,sens_blocks_sd,blocks');
  for (const [name, set] of Object.entries(STATES)) {
    const p = await (await b.newContext()).newPage();
    // the page keeps its functions private; expose them read-only, in the browser alone
    await p.route('**/index.html', async r => {
      const res = await r.fetch(), t = await res.text(), at = 'let LIVE = null, wk = null, rt = 0, gen = 0;';
      if (!t.includes(at)) throw new Error('app/clamp_live/index.html has changed: update the hook');
      await r.fulfill({ response: res, body: t.replace(at, at + ' window.PROBE = () => ({ LIVE, D, XS, S0, s50, lamFor });') });
    });
    await p.goto('http://127.0.0.1:8765/index.html');
    await p.waitForFunction(() => !document.getElementById('load'));
    await p.evaluate(s => {
      for (const [id, v] of Object.entries(s)) {
        if (id === 'preset') { [...document.getElementById('presets').children].find(e => e.textContent === v).click(); continue; }
        const e = document.getElementById(id); e.value = v; e.dispatchEvent(new Event('input', { bubbles: true }));
      }
    }, set);
    await p.waitForTimeout(1000);
    await p.waitForFunction(() => document.getElementById('cstat').textContent.startsWith('live,'), null, { timeout: 120000 });
    const r = await p.evaluate(blocks => {
      const { LIVE, D, XS, S0, s50, lamFor } = window.PROBE(), q = LIVE.p, out = [];
      for (let i = 0; i < blocks; i++) {
        const c = XS.map((x, k) => { let s = 0; for (let t = 0; t < 4; t++) s += FlySim.trial(D, q, lamFor('sugar', x), 0, 500000 + i * 100003 + t * 7919 + k * 13); return s / 4; });
        out.push(s50(c));
      }
      const m = a => a.reduce((x, y) => x + y, 0) / a.length, sd = a => Math.sqrt(a.reduce((x, y) => x + (y - m(a)) ** 2, 0) / (a.length - 1));
      const S = s50(LIVE.s.map(v => v[0])), sens = out.map(x => S0 / x);
      return [document.getElementById('Dv').textContent.replace('×', ''), S.toFixed(2), (S0 / S).toFixed(3), m(out).toFixed(2), sd(out).toFixed(2), m(sens).toFixed(3), sd(sens).toFixed(3), blocks];
    }, BLOCKS);
    console.log([name, ...r].join(','));
    await p.close();
  }
  await b.close();
})();
