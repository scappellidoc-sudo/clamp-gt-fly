require(__dirname + '/../sim.js');
const D = JSON.parse(require('fs').readFileSync(__dirname + '/../data.json'));
const mn9 = D.neurons.map((u,i)=>u.g==='mn9'?i:-1).filter(i=>i>=0);
const conds=[[50,0,0],[50,0,1],[100,0,0],[100,100,0],[100,100,1],[25,0,1],[200,200,0]];
const t0=Date.now();
for (const [s,b,h] of conds){ let tot=0; const R=6;
  for(let r=0;r<R;r++){ const sim=FlySim.make(D, 1234+r*7); sim.sugarHz=s; sim.bitterHz=b; sim.setHunger(h);
    let c=0; for(let k=0;k<10000;k++) sim.tick(i=>{ if(mn9.includes(i)) c++; }); tot+=c/2; }
  console.log(s,b,h,(tot/R).toFixed(1)); }
console.log('ms', Date.now()-t0);
