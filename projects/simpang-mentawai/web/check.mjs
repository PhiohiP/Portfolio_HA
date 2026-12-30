// check.mjs WASM ENCOUNTER_FILE MODE RANGE DELAY WIND  -> lowc nmac mins minh active changes
import fs from 'fs'; const [,,w,f,mode,range,delay,wind]=process.argv;
const {instance:{exports:X}}=await WebAssembly.instantiate(fs.readFileSync(w),{env:{sin:Math.sin,cos:Math.cos,atan2:Math.atan2,log:Math.log,exp:Math.exp}});
const b=fs.readFileSync(f),N=b.readInt32LE(0),T=b.readInt32LE(4),F=new Float32Array(b.buffer.slice(b.byteOffset+8+8*N,b.byteOffset+8+8*N+N*T*24)); const M=new Float32Array(X.memory.buffer);
for(let q=0;q<N;q++){ X.setup(+mode,1,+range,+delay,+wind); M.set(F.subarray(q*T*6,(q+1)*T*6),X.tracks()/4); while(X.step()); const O=M.subarray(X.out()/4); console.log([O[7],O[8],O[9].toFixed(4),O[10].toFixed(2),O[48],O[18]].join(' ')); }
