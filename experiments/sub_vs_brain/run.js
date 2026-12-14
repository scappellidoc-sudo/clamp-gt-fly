const fs=require('fs');require(''+__dirname+'/../../app/clamp_live/sim.js');
const D=JSON.parse(fs.readFileSync(''+__dirname+'/../../app/clamp_live/data.json'));
const CF=process.argv[4]||'conds', C=JSON.parse(fs.readFileSync(''+__dirname+'/'+CF+'.json'));
const mode=process.argv[2]||'soft', NS=+process.argv[3]||8;
const mn9=D.neurons.map((u,i)=>u.g==='mn9'?i:-1).filter(i=>i>=0);
const sugL=D.neurons.map((u,i)=>u.st==='S'?i:-1).filter(i=>i>=0);
const res=[];
for(const c of C){let m=0,sg=0;
 for(let s=0;s<NS;s++){const sim=FlySim.make(D,1234+s*7919);sim.setMode(mode);sim.setDv(c.dv);sim.setKnobs(c.g,c.gb,c.w);
  const cnt=new Float64Array(sim.n);
  for(let k=0;k<12000;k++){if(k===2000){sim.sugarHz=mode==='soft'?c.lam:c.x;sim.bitterHz=mode==='soft'?c.blam:c.x*((c.set==='v1'||c.set==='m2c'||c.set==='m2d')?1:0);}
   sim.tick(k>=2000?(i=>cnt[i]++):null);}
  m+=mn9.reduce((a,i)=>a+cnt[i],0)/mn9.length;sg+=sugL.reduce((a,i)=>a+cnt[i],0)/sugL.length;}
 res.push({...c,sub:m/NS,subsug:sg/NS});}
fs.writeFileSync(__dirname+`/res_${mode}${CF==='conds'?'':'_'+CF}.json`,JSON.stringify(res));console.log('done',mode);
