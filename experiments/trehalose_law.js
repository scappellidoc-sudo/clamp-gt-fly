// Old (T = G·√(1/AKH)) and revised (notebook T1) trehalose law on fasting, clamp and literature conditions.
// Columns: G, DILP, AKH, fasting hours, T, E = G + T and H-energy weight factor wf, old then new.  node experiments/trehalose_law.js
const interp=(xs,ys,x)=>{if(x<=xs[0])return ys[0];for(let i=1;i<xs.length;i++)if(x<=xs[i]){const t=(x-xs[i-1])/(xs[i]-xs[i-1]);return ys[i-1]+t*(ys[i]-ys[i-1])}return ys[ys.length-1]};
const FAST={h:[0,6,24],G:[1,.8,.6],D:[1,.5,.25],A:[1,1.5,4]};
const fl=hr=>{const f=k=>Math.exp(interp(FAST.h,FAST[k].map(Math.log),hr));return{G:f('G'),D:f('D'),A:f('A')}};
const clip=(x,a,b)=>Math.min(b,Math.max(a,x));
const oldT=(G,D,A)=>G*Math.sqrt(1/A), newT=(G,D,A,h)=>0.7*G*Math.sqrt(D)+0.3*A*Math.exp(-h/12);
const wf=E=>E<1?1-0.2*clip((1-E)/0.5,0,1):1;
const sec=G=>5*G*G/(G*G+4);
const row=(name,G,D,A,h)=>{const o=oldT(G,D,A),n=newT(G,D,A,h);console.log([name,G,D,A,h,o,G+o,wf(G+o),n,G+n,wf(G+n)].map(v=>typeof v=='number'?v.toFixed(3):v).join('\t'))};
console.log('cond\tG\tD\tA\th\tT_old\tE_old\twf_old\tT_new\tE_new\twf_new');
for(const h of [0,6,12,24,36,48]){const s=fl(h);row('fast'+h,s.G,s.D,s.A,h)}
for(const G of [0.25,0.5,1,2,4]){row('clampG(Aauto,D=1)',G,1,1/G,0)}
for(const G of [0.5,2]){row('clampG(Aauto,Dsec)',G,sec(G),1/G,0)}
row('AKH x4 fed',1,1,4,0);row('AKH 0.25 fed',1,1,.25,0);row('DILP x4 fed',1,4,1,0);row('DILP 0.25 fed',1,.25,1,0);
row('IPC ablation(G2,D.15,A1)',2,.15,1,0);row('IPC ablation(G2,D.15,A.5)',2,.15,.5,0);
row('AKH-ablation starved24 (A.25)',.6,.25,.25,24);row('AKH x4 at 24h fast',.6,.25,4,24);
