// Notebook entry V2: firing of CB4202 in the live sub-circuit against its drive. Usage: node experiments/vum/rate_cb4202.js <sugar lambda, 0 = none>
const fs=require('fs');require(__dirname+'/../../app/clamp_live/sim.js');
const D=JSON.parse(fs.readFileSync(__dirname+'/../../app/clamp_live/data.json'));
const FS=globalThis.FlySim;
for (const drive of [0,1,2,5,10,25,30]) { let r=0, N=4;
  for (let s=0;s<N;s++){ const sim=FS.make(D,100+s); sim.setMode('soft'); sim.modHz.DA=drive; sim.sugarHz=+process.argv[2]||0;
    let c=0; const da=sim.MOD.DA[0]; for(let k=0;k<10000;k++) sim.tick(k>=2000?(i=>{if(i===da)c++;}):null); r+=c/0.8; }
  console.log(drive, (r/N).toFixed(1)); }
