const out=[];
for(const [z,w] of [[0.2,1],[0.3,2],[0.5,2],[0.7,1],[1,1],[2,1]]){for(const tol of [0.02,0.05]){
 S.z=z;S.w=w;S.tol=tol;S.mode='tr';S.cur=null;render();
 const rows=[...String(els.mt.innerHTML).matchAll(/<tr><td>(.*?)<\/td><td>(.*?)<\/td><td>(.*?)<\/td><\/tr>/g)].map(m=>[m[1].replace(/<[^>]+>/g,'|'),m[2],m[3]]);
 const it=[...String(els.it.innerHTML).matchAll(/<b>(\w+)<\/b><\/td><td>.*?<\/td><td>(.*?)<\/td>/g)].map(m=>[m[1],m[2]]);
 out.push({z,w,tol,rows,it,Th:S._Th});}}
console.log(JSON.stringify(out));
