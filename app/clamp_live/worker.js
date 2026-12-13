// Calcola le curve dose-risposta sulla stessa rete dell'animazione, senza bloccare la pagina.
importScripts('sim.js');
let D = null;
onmessage = async e => {
  if (!D) D = await (await fetch('data.json')).json();
  const { p, jobs, seeds } = e.data;
  for (const j of jobs) {
    const r = [];
    for (let s = 0; s < seeds; s++) r.push(FlySim.trial(D, p, j.lam, j.blam, 1000 + s * 7919 + j.k * 13));
    postMessage({ k: j.k, r });
  }
  postMessage({ done: true });
};
