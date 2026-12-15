// I1 (sub-circuit): does very high IPC firing change any neuron of the live circuit through synapses?
// 640-neuron live network (app/clamp_live), soft stimulus, 1200 ms trials, rates in 200-1200 ms.
// Usage: node experiments/ipc_output/sub_test.js [trials]
const fs = require('fs'), path = require('path');
const APP = path.join(__dirname, '../../app/clamp_live');
require(path.join(APP, 'sim.js'));
const D = JSON.parse(fs.readFileSync(path.join(APP, 'data.json')));
const NT = +process.argv[2] || 30, n = D.neurons.length;
const LAM65 = 3148.5;
const circuit = D.neurons.map((u, i) => (u.mod === 'IPC' ? -1 : i)).filter(i => i >= 0);   // the 620 taste-circuit neurons
const conds = [];
for (const sug of [0, LAM65]) {
  conds.push({ name: 'control_A', sug, ipc: 0, da: 0, seed0: 1 });
  conds.push({ name: 'control_B', sug, ipc: 0, da: 0, seed0: 50001 });
  for (const r of [50, 100, 200, 400]) conds.push({ name: 'IPC_' + r, sug, ipc: r, da: 0, seed0: 1 });
  conds.push({ name: 'positive_CB0573_200', sug, ipc: 0, da: 200, seed0: 1 });
}
function trial(c, seed) {
  const sim = FlySim.make(D, seed); sim.setMode('soft'); sim.modHz.IPC = c.ipc; sim.modHz.DA = c.da;
  const cnt = new Float64Array(n);
  for (let k = 0; k < 12000; k++) { if (k === 2000) sim.sugarHz = c.sug; sim.tick(k >= 2000 ? i => cnt[i]++ : null); }
  return cnt;   // spikes in 1 s = Hz
}
const res = {};
for (const c of conds) {
  const R = []; for (let t = 0; t < NT; t++) R.push(trial(c, c.seed0 + t * 7919));
  res[c.name + '|' + c.sug] = { c, R };
  process.stderr.write('.');
}
const mean = (R, i) => R.reduce((a, r) => a + r[i], 0) / R.length;
const vr = (R, i, m) => R.reduce((a, r) => a + (r[i] - m) ** 2, 0) / (R.length - 1);
const TCRIT = 4.1;   // ~ Bonferroni over 620 neurons, alpha 0.05 two-sided
const out = [];
const mn9 = D.neurons.map((u, i) => u.g === 'mn9' ? i : -1).filter(i => i >= 0);
const ipcIdx = D.neurons.map((u, i) => u.mod === 'IPC' ? i : -1).filter(i => i >= 0);
for (const sug of [0, LAM65]) {
  const A = res['control_A|' + sug].R;
  for (const name of ['control_B', 'IPC_50', 'IPC_100', 'IPC_200', 'IPC_400', 'positive_CB0573_200']) {
    const B = res[name + '|' + sug].R;
    let nsig = 0, maxd = 0, maxi = -1, sigList = [];
    for (const i of circuit) {
      const ma = mean(A, i), mb = mean(B, i), se = Math.sqrt(vr(A, i, ma) / A.length + vr(B, i, mb) / B.length);
      const d = mb - ma, t = se > 0 ? d / se : (d !== 0 ? Infinity : 0);
      if (Math.abs(d) > Math.abs(maxd)) { maxd = d; maxi = i; }
      if (Math.abs(t) > TCRIT && Math.abs(d) >= 0.5) { nsig++; sigList.push(D.neurons[i].t + ' ' + d.toFixed(1)); }
    }
    const m9 = R => R.map(r => mn9.reduce((a, i) => a + r[i], 0) / mn9.length);
    const a9 = m9(A), b9 = m9(B), ma9 = a9.reduce((a, b) => a + b) / NT, mb9 = b9.reduce((a, b) => a + b) / NT;
    const se9 = Math.sqrt(a9.reduce((a, x) => a + (x - ma9) ** 2, 0) / (NT - 1) / NT + b9.reduce((a, x) => a + (x - mb9) ** 2, 0) / (NT - 1) / NT);
    const ipcHz = mean(B.map(r => [ipcIdx.reduce((a, i) => a + r[i], 0) / ipcIdx.length]), 0);
    out.push({ sugar_grn_hz: sug ? 65 : 0, condition: name, ipc_hz: +ipcHz.toFixed(1), n_circuit_neurons_changed: nsig,
      largest_change_hz: +maxd.toFixed(2), largest_change_neuron: maxi >= 0 ? D.neurons[maxi].t : '-', mn9_control: +ma9.toFixed(1), mn9: +mb9.toFixed(1),
      mn9_diff_ci95: [+(mb9 - ma9 - 1.96 * se9).toFixed(1), +(mb9 - ma9 + 1.96 * se9).toFixed(1)], changed: sigList.slice(0, 8).join('; ') });
  }
}
console.log(JSON.stringify(out, null, 1));
