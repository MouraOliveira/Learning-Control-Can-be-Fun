const o=[];for(const [kk,kp,ki] of [[1,4,0],[1,4,2],[0,4,0],[0,4,2],[0,10,4]]){k=kk;Kp=kp;Ki=ki;
 const ph=PH.map(p=>{const s=sim(p.m,p.T);return{n:p.n,T:p.T,t:s.ts,y:s.Y,e:s.E,eEnd:s.E[s.E.length-1]}});
 o.push({k:kk,Kp:kp,Ki:ki,theory:theory(),type:typeN(),stable:stable(),ph})}
console.log(JSON.stringify(o));
