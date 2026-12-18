const o=[];for(const pl of ['lag','osc','dead'])for(const aw of [false,true]){els.kp.value='3';els.ki.value='4';els.kd.value='0';els.plant.value=pl;els.noise.checked=false;els.sat.checked=true;els.aw.checked=aw;els.dist.value='-0.5';const r=sim();o.push([pl,aw,Math.max(...r.u),metrics(r).ov])}
console.log(JSON.stringify(o));
