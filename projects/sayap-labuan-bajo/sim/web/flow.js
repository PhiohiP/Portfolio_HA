/* The current behind the aircraft: warped noise stretched along one diagonal, five colours, drawn small and scaled up. */
const FS = `precision highp float;uniform vec2 r;uniform float t,k,o;
float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*f*(f*(f*6.-15.)+10.);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){float a=.5,s=0.;for(int i=0;i<4;i++){s+=a*n(p);p=mat2(1.6,1.2,-1.2,1.6)*p+3.1;a*=.5;}return s;}
vec3 ramp(float x){vec3 a=vec3(.031,.051,.078),b=vec3(.102,.361,.675),c=vec3(.141,.459,.769),d=vec3(.243,.639,.882),e=vec3(.847,.961,.953);vec3 z=mix(a,b,smoothstep(.16,.42,x));z=mix(z,c,smoothstep(.40,.52,x));z=mix(z,d,smoothstep(.50,.68,x));return mix(z,e,smoothstep(.68,.94,x));}
void main(){vec2 u=(gl_FragCoord.xy-.5*r)/min(r.x,r.y);float an=.72;vec2 q=mat2(cos(an),-sin(an),sin(an),cos(an))*u;q=vec2(q.x*cos(0.)+0.,q.y);
 vec2 s=vec2(dot(u,vec2(.75,.66)),dot(u,vec2(-.66,.75)));
 float w1=fb(vec2(s.x*.75-t*.035,s.y*1.5+t*.012)),w2=fb(vec2(s.x*1.1+w1*1.7+4.,s.y*2.1-t*.02));
 s.y+=o;float y=s.y+(w1-.5)*.62+(w2-.5)*.26;
 float body=smoothstep(.86,.10,abs(y-.02))*1.02;
 float band=.5+.5*sin(y*7.2+w2*3.4+.6);
 float str=fb(vec2(s.x*.55+w2*.8,y*15.+w1*5.))*.55+fb(vec2(s.x*.9,y*34.+w2*7.))*.28;
 float v=body*(.34+.44*band+.34*(str-.36));
 v*=1.-o*3.1*(1.-smoothstep(.02,.44,gl_FragCoord.y/r.y));v*=mix(1.,.86+.14*n(s*3.),.6);
 gl_FragColor=vec4(ramp(clamp(v*k,0.,1.)),1.);}`;
export function flow(cv, grain, calm) {
  const g = cv.getContext('webgl', { antialias: false, alpha: false, powerPreference: 'low-power' }); const st = { k: 1.1, to: 1.1 };
  { const c = document.createElement('canvas'); c.width = c.height = 160; const x = c.getContext('2d'), d = x.createImageData(160, 160); for (let i = 0; i < d.data.length; i += 4) { d.data[i] = d.data[i + 1] = d.data[i + 2] = Math.random() * 255; d.data[i + 3] = 255; } x.putImageData(d, 0, 0); const fit = () => { grain.width = innerWidth; grain.height = innerHeight; const q = grain.getContext('2d'); q.fillStyle = q.createPattern(c, 'repeat'); q.fillRect(0, 0, grain.width, grain.height); }; fit(); addEventListener('resize', fit); }
  if (!g) { cv.style.background = 'linear-gradient(35deg,#080d14 20%,#1a5cac 42%,#3ea3e1 55%,#1a5cac 70%,#080d14 88%)'; return st; }
  const sh = (t, s) => { const o = g.createShader(t); g.shaderSource(o, s); g.compileShader(o); if (!g.getShaderParameter(o, g.COMPILE_STATUS)) console.error(g.getShaderInfoLog(o)); return o; }, p = g.createProgram(); g.attachShader(p, sh(g.VERTEX_SHADER, 'attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}')); g.attachShader(p, sh(g.FRAGMENT_SHADER, FS)); g.linkProgram(p); g.useProgram(p);
  g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer()); g.bufferData(g.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), g.STATIC_DRAW); g.enableVertexAttribArray(0); g.bindAttribLocation(p, 0, 'a'); g.vertexAttribPointer(g.getAttribLocation(p, 'a'), 2, g.FLOAT, false, 0, 0); const U = ['r', 't', 'k', 'o'].map(n => g.getUniformLocation(p, n));
  let last = 0, dirty = 1; const fit = () => { const s = Math.min(.6, 820 / innerWidth); cv.width = Math.round(innerWidth * s); cv.height = Math.round(innerHeight * s); g.viewport(0, 0, cv.width, cv.height); dirty = 1; }; fit(); addEventListener('resize', fit);
  const loop = now => { requestAnimationFrame(loop); if (document.hidden || now - last < 40) return; const dt = Math.min(.1, (now - last) / 1e3); last = now; const mv = Math.abs(st.to - st.k) > .002; if (calm && !mv && !dirty) return; dirty = 0; st.k += (st.to - st.k) * (calm ? 1 : 1 - Math.exp(-dt * 1.5)); g.uniform2f(U[0], cv.width, cv.height); g.uniform1f(U[1], calm ? 40 : 40 + now / 1e3); g.uniform1f(U[2], st.k); g.uniform1f(U[3], .24 * Math.max(0, (st.k - .74) / .36)); g.drawArrays(g.TRIANGLES, 0, 3); }; requestAnimationFrame(loop); return st;
}
