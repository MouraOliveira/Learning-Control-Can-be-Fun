const o={};for(const K of [0.2,0.3849,2/(3*Math.sqrt(3)),0.39]){o[K]={roots:roots(K),status:status(K,roots(K)),step:step(K)}}console.log(JSON.stringify(o));
