// General PID Explorer (release v1.2): all guided experiments, run with the lab's own functions.
const OUT=[];
function one(name,set,opts){ const st=Object.assign(JSON.parse(JSON.stringify(DEFAULTS)),JSON.parse(JSON.stringify(set)));
  delete st.disp; Object.assign(S,st); procTF=parseTF(S.G); const c=cfg(); const o=simulate(c,Object.assign({naive:true},opts||{}));
  const clean=S.noise>0?simulate(c,{naive:true,noNoise:true}):o; const m=metricsOf(clean,c,'yt'),mn=metricsOf(clean,c,'yn');
  let big=false; for(let k=0;k<o.N;k++) if(!isFinite(o.y[k])||Math.abs(o.y[k])>1e6){big=true;break;}
  const d=o.des; return {name,cfg:c,naiveShown:!!st.naive,N:o.N,dt:o.dt,Ld:o.Ld,limited:o.limited,banner:big,Ks:d.Ks,mode:d.mode,strictFix:d.strictFix,GFB:{num:d.GFB.num,den:d.GFB.den},m,mn,
    yt:Array.from(o.yt),y:Array.from(o.y),u:Array.from(o.u),ur:Array.from(o.ur),yn:Array.from(o.yn),un:Array.from(o.un),urn:Array.from(o.urn),clean:S.noise>0?{yt:Array.from(clean.yt),ur:Array.from(clean.ur)}:null}; }
for(const ex of EXPS) OUT.push(one(ex.title.replace(/<[^>]+>/g,''),ex.set));
console.log(JSON.stringify(OUT));
