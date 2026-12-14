// LIF network of Shiu et al. 2024, same equations and constants as flystate/engine.py (numpy),
// run on the sub-circuit of FAFB v783 that is active for sugar and bitter taste.
// One trial, every neuron updated every step (620 neurons is small).
(function (root) {
  const P = { dt: 0.1, v0: -52, vrst: -52, vth: -45, tm: 20, tau: 5, trfc: 2.2, tdly: 1.8, wsyn: 0.275, fpoi: 250 };

  function hill(x, K, n) { return x <= 0 ? 0 : x ** n / (K ** n + x ** n); }

  function make(D, seed) {
    const n = D.neurons.length;
    const a = Math.exp(-P.dt / P.tm), b = Math.exp(-P.dt / P.tau);
    const c = P.tau / (P.tau - P.tm) * (Math.exp(-P.dt / P.tau) - Math.exp(-P.dt / P.tm));
    const wpoi = P.wsyn * P.fpoi, d = Math.round(P.tdly / P.dt), rfc = Math.round(P.trfc / P.dt) - 1;
    // CSR of outgoing synapses
    const E = D.edges, m = E.pre.length;
    const ptr = new Int32Array(n + 1);
    for (let k = 0; k < m; k++) ptr[E.pre[k] + 1]++;
    for (let i = 0; i < n; i++) ptr[i + 1] += ptr[i];
    const tgt = new Int32Array(m), w = new Float32Array(m), fill = ptr.slice(0, n);
    for (let k = 0; k < m; k++) { const j = fill[E.pre[k]]++; tgt[j] = E.post[k]; w[j] = E.w[k] * P.wsyn; }
    const sug = [], bit = [], nrfc = new Int32Array(n).fill(rfc);
    D.neurons.forEach((u, i) => { if (u.st === 'S') sug.push(i); if (u.st === 'B') bit.push(i); });
    // stimulus: 'hard' = Shiu (68.75 mV per event, stimulated neurons without refractoriness); 'soft' = 0.25 mV per event (C1)
    const vth = new Float32Array(n).fill(P.vth);
    let wstim = wpoi;
    const setMode = mode => {
      wstim = mode === 'soft' ? 0.25 : wpoi;
      nrfc.fill(rfc); if (mode !== 'soft') for (const i of sug.concat(bit)) nrfc[i] = -1;
    };
    const v = new Float32Array(n).fill(P.v0), g = new Float32Array(n), refr = new Int32Array(n);
    const ring = Array.from({ length: d }, () => new Float32Array(n)), closed = new Uint8Array(n);
    const gain = new Float32Array(n).fill(1);
    let s = (seed >>> 0) || 1;
    const rnd = () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; };
    // modulatory neurons (M3): strong Poisson drive, like Shiu's stimulus; slow rate estimated with tau
    const MOD = { DA: [], IPC: [] };
    D.neurons.forEach((u, i) => { if (u.mod) MOD[u.mod].push(i); });
    const modOf = new Int8Array(n).fill(-1); MOD.DA.forEach(i => modOf[i] = 0); MOD.IPC.forEach(i => modOf[i] = 1);
    const TAUM = 200, dm = Math.exp(-P.dt / TAUM);
    const sim = { MOD, modHz: { DA: 0, IPC: 0 }, modRate: { DA: 0, IPC: 0 }, mode: 'hard', vth, n, t: 0, step: 0, sugarHz: 0, bitterHz: 0, hunger: 0, ptr, tgt, w, sug, bit, v };

    sim.setHunger = h => {
      sim.hunger = h;
      const gs = 1 + 0.5 * hill(h, 0.3, 4), gb = 1 - 0.5 * hill(h, 0.7, 4);   // coupling.yaml layer H (legacy X1 rule, not used by the app)
      D.neurons.forEach((u, i) => { gain[i] = u.m === 's' ? gs : u.m === 'b' ? gb : 1; });
    };
    // clamp: output gain of the sugar GRNs (1 + g), of the 6 GABA neurons on the bitter GRNs (1 + gb), global weight scale
    const G6 = new Set(['720575940620553094','720575940621818790','720575940623208141','720575940630951424','720575940614635175','720575940623154712']);
    let ws = 1;
    sim.setKnobs = (g, gb, wscale) => {
      ws = wscale;
      D.neurons.forEach((u, i) => { gain[i] = (u.m === 's' ? 1 + g : G6.has(u.id) ? 1 + gb : 1) * ws; });
    };
    sim.setMode = m => { sim.mode = m; setMode(m); };
    // chronic state: threshold of the sugar GRNs raised by dv mV (M2b)
    sim.setDv = dv => { D.neurons.forEach((u, i) => { vth[i] = P.vth + (u.m === 's' ? dv : 0); }); };
    sim.reset = () => { v.fill(P.v0); g.fill(0); refr.fill(0); ring.forEach(r => r.fill(0)); sim.t = 0; sim.step = 0; };

    // advance one dt; calls onSpike(i, tms) for each spike
    sim.tick = onSpike => {
      const slot = sim.step % d, R = ring[slot], spk = [];
      for (let i = 0; i < n; i++) {
        if (refr[i] <= 0) {
          v[i] = P.v0 + (v[i] - P.v0) * a + g[i] * c;
          g[i] *= b;
          refr[i]--;
          if (v[i] > vth[i]) { spk.push(i); closed[i] = 1; } else closed[i] = 0;
        } else { refr[i]--; closed[i] = 1; }
      }
      for (let i = 0; i < n; i++) { if (R[i] !== 0) { if (!closed[i]) g[i] += R[i]; R[i] = 0; } }
      for (const i of spk) { const gi = gain[i]; for (let k = ptr[i]; k < ptr[i + 1]; k++) R[tgt[k]] += w[k] * gi; }
      const ps = sim.sugarHz * P.dt / 1000, pb = sim.bitterHz * P.dt / 1000;
      if (ps > 0) for (const i of sug) if (rnd() < ps && !closed[i]) v[i] += wstim;
      if (pb > 0) for (const i of bit) if (rnd() < pb && !closed[i]) v[i] += wstim;
      const pd = sim.modHz.DA * P.dt / 1000, pi = sim.modHz.IPC * P.dt / 1000;
      if (pd > 0) for (const i of MOD.DA) if (rnd() < pd && !closed[i]) v[i] += wpoi;
      if (pi > 0) for (const i of MOD.IPC) if (rnd() < pi && !closed[i]) v[i] += wpoi;
      sim.modRate.DA *= dm; sim.modRate.IPC *= dm;
      for (const i of spk) { const k = modOf[i]; if (k === 0) sim.modRate.DA += 1000 / (TAUM * MOD.DA.length); else if (k === 1) sim.modRate.IPC += 1000 / (TAUM * MOD.IPC.length); }
      sim.step++; sim.t = sim.step * P.dt;
      for (const i of spk) { v[i] = P.vrst; g[i] = 0; refr[i] = nrfc[i]; if (onSpike) onSpike(i, sim.t); }
    };
    sim.setMode('hard'); sim.setDv(0); sim.setKnobs(0, 0, 1);
    return sim;
  }
  root.FlySim = { make, P };
})(typeof window !== 'undefined' ? window : globalThis);

// One trial of the single model (same network as the animation), for the dose-response curves:
// soft stimulus, 1200 ms, MN9 rate (mean of the two) between 200 and 1200 ms, as in the whole-brain sweeps.
(function (root) {
  root.FlySim.trial = (D, p, lam, blam, seed) => {
    const sim = root.FlySim.make(D, seed);
    sim.setMode('soft'); sim.setDv(p.dv || 0); sim.setKnobs(p.g || 0, p.gb || 0, p.w || 1);
    sim.modHz.DA = p.rDA || 0; sim.modHz.IPC = p.rIPC || 0;
    const mn = []; D.neurons.forEach((u, i) => { if (u.g === 'mn9') mn.push(i); });
    let c = 0; const on = i => { if (mn.includes(i)) c++; };
    // test switch: the dopamine gain follows the measured CB0573 rate (every 10 ms) instead of the hunger proxy
    const daGain = () => (1 + (p.gInR || 0)) * (1 + 0.36 * Math.min(1, Math.max(0, (sim.modRate.DA - 2) / 28))) - 1;
    for (let k = 0; k < 12000; k++) { if (k === 2000) { sim.sugarHz = lam; sim.bitterHz = blam; } if (p.daSpk && k % 100 === 0) sim.setKnobs(daGain(), p.gb || 0, p.w || 1); sim.tick(k >= 2000 ? on : null); }
    return c / mn.length;
  };
})(typeof window !== 'undefined' ? window : globalThis);
