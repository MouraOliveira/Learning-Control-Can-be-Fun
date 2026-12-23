// General PID Explorer (release v1.2): challenging conditions and step-size sensitivity.
const OUT=[];
function one(name,set,opts){const st=Object.assign(JSON.parse(JSON.stringify(DEFAULTS)),set);delete st.disp;Object.assign(S,st);procTF=parseTF(S.G);const c=cfg();
 const o=simulate(c,Object.assign({naive:true},opts||{}));const clean=S.noise>0?simulate(c,Object.assign({naive:true,noNoise:true},opts||{})):o;let big=false;for(let k=0;k<o.N;k++)if(!isFinite(o.y[k])||Math.abs(o.y[k])>1e6){big=true;break;}
 OUT.push({name,cfg:c,naiveShown:!!st.naive,N:o.N,dt:o.dt,Ld:o.Ld,limited:o.limited,banner:big,Ks:o.des.Ks,mode:o.des.mode,m:metricsOf(clean,c,'yt'),mn:metricsOf(clean,c,'yn'),
 yt:Array.from(o.yt),y:Array.from(o.y),u:Array.from(o.u),ur:Array.from(o.ur),yn:Array.from(o.yn),clean:S.noise>0?{ur:Array.from(clean.ur)}:null});}
const set=id=>{const q=Object.assign({},EXPS.find(e=>e.id===id).set);delete q.disp;return q;};
// step-size sensitivity: the lab's own option nbase (4000 by default) sets the number of steps
for(const nb of [4000,8000])for(const id of ['base','kick','int','wind'])one(id+'_n'+nb,set(id),{nbase:nb});
// stability limit: P control of 1/(s+1)^3, exact ultimate gain Kp = 8
const P3={G:'1/(1+s)^3',L:0,KiOn:false,KdOn:false,d:0,Tsim:60,td:60};
for(const K of [7.5,8,8.5])one('ult_'+K,Object.assign({Kp:K},P3));
// time delay that is not a multiple of the step
one('delay_nonmult',{L:0.333});
// windup: PI example of Vrancic et al. (2024), IFAC PID 2024, pp. 41-44
const AW={G:'1/((1+s)*(1+0.02s))',L:0,Kp:50,Ki:50,KdOn:false,d:0,td:3,Tsim:3,actOn:true,naive:true};
one('ref28_Umax2',Object.assign({lo:-1e6,hi:2},AW));one('ref28_40_-1',Object.assign({lo:-1,hi:40},AW));
// saturation with both filters; noise with the default filter
one('wind_filters',Object.assign(set('wind'),{n:1,nr:1,Tfr:0.3}));one('noise_Tf0.1',Object.assign(set('noise'),{Tf:0.1}));
console.log(JSON.stringify(OUT));
