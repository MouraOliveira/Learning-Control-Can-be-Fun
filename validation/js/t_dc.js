const o={};for(const K of [1,3,5,6,7,9]){o[K]={roots:roots(K),status:status(K,roots(K)),step:step(K)}}console.log(JSON.stringify(o));
