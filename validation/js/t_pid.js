const cfgs=[];
for(const pl of ['lag','osc','dead'])for(const n of ['P only','PI','PD','PID'])cfgs.push({pl,n,g:PRE[n],sat:false,aw:true});
cfgs.push({pl:'dead',n:'P too high',g:PRE['P too high'],sat:false,aw:true});
cfgs.push({pl:'lag',n:'Windup demo (AW off)',g:PRE['Windup demo'],sat:true,aw:false});
cfgs.push({pl:'lag',n:'Windup demo (AW on)',g:PRE['Windup demo'],sat:true,aw:true});
const out=[];
for(const c of cfgs){els.kp.value=String(c.g[0]);els.ki.value=String(c.g[1]);els.kd.value=String(c.g[2]);els.plant.value=c.pl;
 els.noise.checked=false;els.sat.checked=c.sat;els.aw.checked=c.aw;els.dist.value='-0.5';
 const r=sim();out.push({...c,t:r.t,y:r.y,u:r.u,m:metrics(r)});}
console.log(JSON.stringify(out));
