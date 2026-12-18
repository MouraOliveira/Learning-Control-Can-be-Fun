function run(pl,g,sat,aw,noise){els.kp.value=String(g[0]);els.ki.value=String(g[1]);els.kd.value=String(g[2]);els.plant.value=pl;els.noise.checked=noise;els.sat.checked=sat;els.aw.checked=aw;els.dist.value='-0.5';const r=sim();return{pl,g,sat,aw,noise,t:r.t,y:r.y,u:r.u,m:metrics(r),DT}}
const o=[];
for(const pl of ['osc','dead'])for(const aw of [false,true])o.push(run(pl,[3,4,0],true,aw,false));
o.push(run('lag',[3,1.5,0.8],false,true,true));
o.push(run('dead',[3,1.5,0.8],false,true,false));
o.push(run('dead',[3,0,1],false,true,false));o.push(run('dead',[10,0,0],false,true,false));
console.log(JSON.stringify(o));
