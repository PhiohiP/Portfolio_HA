import fs from 'fs';import {MeshoptSimplifier as S} from 'meshoptimizer';await S.ready;
const M=JSON.parse(fs.readFileSync('../raw.json')),b=fs.readFileSync('../raw.bin'),ab=b.buffer.slice(b.byteOffset,b.byteOffset+b.length);let o=0;const out=[],meta=[];let off=0;
for(const m of M){const t=new Uint32Array(ab,o,m.nt*3);o+=m.nt*12;const P=new Float32Array(ab,o,m.nv*18);o+=m.nv*72;const fl=new Float32Array(ab,o,m.nv);o+=m.nv*4;
 const at=new Float32Array(m.nv*6);for(let i=0;i<m.nv;i++)for(let k=0;k<3;k++){at[i*6+k]=P[m.nv*9+i*3+k];at[i*6+3+k]=P[m.nv*15+i*3+k]}
 const [I,e]=S.simplifyWithAttributes(t,P.subarray(0,m.nv*3),3,at,6,[.6,.6,.6,.6,.6,.6],null,Math.floor(11000)*3,.02,[]);
 const mp=new Map();for(const i of I)if(!mp.has(i))mp.set(i,mp.size);const nv=mp.size,q=new Int16Array(nv*18),f=new Uint8Array(nv+(4-nv%4)%4),ix=new Uint16Array(I.length+(I.length%2));for(const [i,j] of mp){for(let k=0;k<6;k++)for(let c=0;c<3;c++)q[(k*nv+j)*3+c]=Math.round(P[(k*m.nv+i)*3+c]*12000);f[j]=Math.round(fl[i]*255)}I.forEach((x,i)=>ix[i]=mp.get(x));
 for(const a of[q,f,ix]){const u=Buffer.from(a.buffer,a.byteOffset,a.byteLength);out.push(u);if(u.length%4){out.push(Buffer.alloc(4-u.length%4));}}
 const pd=x=>x+(4-x%4)%4;meta.push({n:m.n,h:m.h,nv,ni:I.length,p:off,f:off+pd(q.byteLength),i:off+pd(q.byteLength)+pd(f.byteLength)});off+=pd(q.byteLength)+pd(f.byteLength)+pd(ix.byteLength);console.log(m.n,m.nv,'->',nv,'tri',I.length/3,'err',e.toFixed(4))}
const h=Buffer.from(JSON.stringify(meta));const L=Buffer.alloc(4);const hp=Buffer.concat([h,Buffer.alloc((4-h.length%4)%4,32)]);L.writeUInt32LE(hp.length);fs.writeFileSync('../../web/people.bin',Buffer.concat([L,hp,...out]));console.log(fs.statSync('../../web/people.bin').size)
