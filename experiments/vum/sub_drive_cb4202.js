// Notebook entry V2: fast effect of the hunger neuron CB4202 on MN9 in the live sub-circuit (sugar GRNs at 65 Hz, 20 trials).
// Usage: node experiments/vum/sub_drive_cb4202.js
const fs=require('fs');require(__dirname+'/../../app/clamp_live/sim.js');
const D=JSON.parse(fs.readFileSync(__dirname+'/../../app/clamp_live/data.json'));
const lamx=[800,1100,1300,1500,2500,3750,5000,6500,8500,9000],sy=[0,6.1,14.8,22.2,49.3,79.6,105.8,134.9,166.9,174.1];
const interp=(xs,ys,x)=>{for(let i=1;i<xs.length;i++) if(x<=xs[i]) return ys[i-1]+(ys[i]-ys[i-1])*(x-xs[i-1])/(xs[i]-xs[i-1]);};
const lam=interp(sy,lamx,65);
for (const rDA of [0,1,25]) { const r=[]; for(let s=0;s<20;s++) r.push(globalThis.FlySim.trial(D,{g:0,gb:0,rDA,rIPC:0},lam,0,1000+s));
  const m=r.reduce((a,b)=>a+b)/r.length, sd=Math.sqrt(r.reduce((a,b)=>a+(b-m)**2,0)/(r.length-1)); console.log(rDA, m.toFixed(2), sd.toFixed(2)); }
