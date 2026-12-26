// Loads the points and draws them. Every point carries its paint colour and how much sky, sun and lamp light reaches it, so the page can change the hour and cut the power.
export const SPACES = { street: { org: [318, 112, -24], step: .0025 }, city: { org: [-1320, -1320, -60], step: .0445 }, rick: { org: [-2, -2, -.2], step: .001 } };

async function bytes(name, progress) {
  const r = await fetch(`data/${name}.bin`); if (!r.ok) throw new Error(name);
  let raw;
  if (progress && r.body) { // say how much has arrived
    const total = +r.headers.get('content-length') || 3e6, parts = []; let got = 0; const rd = r.body.getReader();
    for (;;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); got += value.length; progress(Math.min(1, got / total)); }
    raw = new Uint8Array(got); let o = 0; for (const p of parts) { raw.set(p, o); o += p.length; }
  } else raw = new Uint8Array(await r.arrayBuffer());
  // some hosts unpack gzip on the way, some don't
  if (raw[0] === 0x1f && raw[1] === 0x8b) raw = new Uint8Array(await new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
  return raw;
}
export async function loadChunk(name, progress) {
  const raw = await bytes(name, progress), n = raw.length / 16, col = i => raw.subarray(i * n, (i + 1) * n);
  const buf = new ArrayBuffer(n * 20), u16 = new Uint16Array(buf), u8 = new Uint8Array(buf);
  for (let a = 0; a < 3; a++) { const hi = col(a * 2), lo = col(a * 2 + 1); let v = 0; for (let i = 0; i < n; i++) { const z = hi[i] << 8 | lo[i]; v = (v + ((z >>> 1) ^ -(z & 1))) & 65535; u16[i * 10 + a] = v; } }
  const c = [...Array(10)].map((_, i) => col(6 + i));
  for (let i = 0; i < n; i++) { const o = i * 20 + 8; u8[o] = c[1][i] + c[0][i]; u8[o + 1] = c[0][i]; u8[o + 2] = c[2][i] + c[0][i]; u8[o + 3] = c[3][i]; u8[o + 4] = c[4][i]; u8[o + 5] = c[5][i]; u8[o + 6] = c[7][i] + c[6][i]; u8[o + 7] = c[6][i]; u8[o + 8] = c[8][i] + c[6][i]; u8[o + 9] = c[9][i]; }
  // the file is sorted by place to pack well; shuffle so that drawing fewer points thins evenly
  const u32 = new Uint32Array(buf); let s = 12345;
  for (let i = n - 1; i > 0; i--) { s = Math.imul(s ^ s >>> 15, 2246822519) + 1 | 0; const k = (s >>> 0) % (i + 1), a = i * 5, b = k * 5; for (let q = 0; q < 5; q++) { const t = u32[a + q]; u32[a + q] = u32[b + q]; u32[b + q] = t; } }
  return { buf, n };
}
export async function loadRick() { const r = await bytes('rick'), n = r.length / 16, buf = new Uint8Array(n * 20); for (let i = 0; i < n; i++) buf.set(r.subarray(i * 16, i * 16 + 16), i * 20); return { buf: buf.buffer, n }; }

const SKY = `
uniform vec3 uSun; uniform float uDay,uNight;
vec3 sky(vec3 d){ float h=clamp(d.z,-.05,1.), s=max(0.,dot(d,uSun));
  vec3 day=mix(vec3(.93,.80,.62),vec3(.60,.70,.76),smoothstep(0.,.6,h))+vec3(.5,.26,.05)*pow(s,6.)+vec3(.5,.35,.15)*pow(s,60.);
  vec3 dusk=mix(vec3(.74,.36,.24),vec3(.12,.15,.30),smoothstep(-.02,.42,h))+vec3(.42,.16,.02)*pow(s,4.);
  vec3 night=mix(vec3(.105,.085,.125),vec3(.022,.032,.075),smoothstep(-.02,.45,h))+vec3(.17,.065,.03)*pow(s,5.);
  return mix(mix(dusk,day,uDay),night,uNight); }`;
const VS = `#version 300 es
precision highp float;
layout(location=0) in vec3 aP; layout(location=1) in vec4 aC; layout(location=2) in vec2 aK; layout(location=3) in vec4 aL;
uniform mat4 uM; uniform vec3 uEye,uOrg,uCut,uHeart; uniform float uStep,uGrow,uTime,uPx,uExpo,uSweep,uWave,uAz,uRide; uniform vec4 uCart;
${SKY}
out vec3 vC;
float hash(float n){return fract(sin(n*12.9898)*43758.5453);}
void main(){
  vec3 p=aP*uStep+uOrg; float kind=floor(aK.x/32.), sunv=mod(aK.x,32.)/15., r=hash(float(gl_VertexID)+aP.x*.37), size=exp2(aK.y/12.-9.)*uGrow;
  if(uRide>.5){ // the rickshaw: turn the wheels, then put it on the street
    if(kind>4.5){ vec2 c=vec2(kind<5.5?1.12:-.42,.35), q=p.yz-c; float a=-uCart.w, s=sin(a), k=cos(a); p.yz=c+vec2(q.x*k-q.y*s,q.x*s+q.y*k); }
    float s=sin(uCart.z), k=cos(uCart.z); p=vec3(p.x*k-p.y*s+uCart.x,p.x*s+p.y*k+uCart.y,p.z+.03); }
  else if(kind>.5&&kind<1.5) p.xy+=vec2(sin(uTime*1.1+p.x*1.7+p.z*2.1),cos(uTime*.9+p.y*1.9+p.z*1.6))*.022;
  else if(kind>1.5&&kind<2.5){ float h=clamp((p.z-13.)/22.,0.,1.); p+=h*vec3(sin(uTime*.5+p.x*.05),cos(uTime*.43+p.y*.06),.6*sin(uTime*.7+p.x*.04+p.y*.03))*1.5; }
  else if(kind>3.5&&kind<4.5) p.z+=sin(uTime*.8+floor(p.x*.02)*2.+floor(p.y*.02))*.09;
  vec3 alb=pow(aC.rgb/63.,vec3(2.2)); float open=pow(aC.a/31.,2.);
  // the current: gone from the street first, later it comes back in a ring that starts at the courtyard
  float on=max(uCut.x,smoothstep(0.,14.,uWave-length(p.xy-uHeart.xy)-r*9.));
  vec3 mains=pow(aL.rgb/63.,vec3(2.))*4.; float batt=pow(aL.a/63.,2.)*4.;
  if(uRide>.5) mains=vec3(.42,.34,.24)*open;
  vec3 up=mix(mix(vec3(.155,.165,.30),vec3(1.12,1.02,.90),uDay),vec3(.05,.062,.13),uNight);
  vec3 L=up*(open+.035)+vec3(2.5,1.55,.78)*sunv*uDay*uDay+mains*on*mix(.95,1.15,1.-uDay)+vec3(1.,.50,.17)*batt*(.92+.08*sin(uTime*9.+p.x*3.));
  vec3 c=alb*L*uExpo; c=1.-exp(-c*1.25); c=pow(c,vec3(.4545));
  gl_Position=uM*vec4(p,1.); float z=gl_Position.w; vec3 v=p-uEye; float d=length(v);
  // haze: thin in the lane, thick over the city
  float f=1.-exp(-d*mix(.0009,.0045,uDay)); c=mix(c,sky(vec3(v.xy/d,max(v.z/d,.0))),f);
  // the first turn of the scanner
  if(uSweep<7.){ float a=atan(v.y,v.x)-uAz; a=mod(a+3.14159,6.28318); float age=uSweep*1.15-a-r*.12; if(age<0.){gl_Position=vec4(2.,2.,2.,1.);gl_PointSize=0.;vC=vec3(0.);return;} float h=exp(-age*3.); c=mix(mix(vec3(dot(c,vec3(.4,.5,.1)))*vec3(.9,.86,.72),c,smoothstep(.2,2.2,age)),vec3(1.,.36,.52),h); }
  gl_PointSize=clamp(uPx*size/z,1.,34.); vC=c;
}`;
const FS = `#version 300 es
precision mediump float; in vec3 vC; out vec4 o; void main(){vec2 d=gl_PointCoord-.5; if(dot(d,d)>.25)discard; o=vec4(vC,1.);}`;
const QVS = `#version 300 es
void main(){vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);gl_Position=vec4(p,0.,1.);}`;
const QFS = `#version 300 es
precision highp float; uniform sampler2D uC; uniform highp sampler2D uD; uniform vec3 uX,uU,uF,uPaper; uniform vec2 uNF,uFov,uSize; uniform vec3 uGround; uniform float uUp; uniform float uEdl,uR,uVeil,uIn,uShut; ${SKY} out vec4 o;
float lin(float d){return uNF.x*uNF.y/(uNF.y-d*(uNF.y-uNF.x));}
void main(){ ivec2 q=ivec2(gl_FragCoord.xy), sz=ivec2(uSize); float d=texelFetch(uD,q,0).r; vec2 uv=gl_FragCoord.xy/uSize, e=uv*2.-1.; vec3 c;
  if(d>=1.){ vec3 v=normalize(uF+uX*e.x/uFov.x+uU*e.y/uFov.y); c=mix(uPaper,mix(sky(vec3(v.xy,max(v.z,0.))),uGround,v.z<0.?exp(uUp/v.z*mix(.0009,.0045,uDay)):0.),uIn*mix(1.,smoothstep(.06,.42,v.z),uShut)); }
  else { float z=log2(lin(d)),s=0.; for(int i=0;i<8;i++){ float a=float(i)*.7854; ivec2 k=clamp(q+ivec2(round(vec2(cos(a),sin(a))*uR)),ivec2(0),sz-1); float n=texelFetch(uD,k,0).r; if(n<1.) s+=min(max(0.,z-log2(lin(n))),.09); } c=texelFetch(uC,q,0).rgb*exp(-s*uEdl); }
  // a veil behind the words: bottom left on a wide screen, along the bottom on a tall one
  float wide=step(1.1,uSize.x/uSize.y), veil=mix(1.-smoothstep(.1,.55,uv.y),(1.-smoothstep(.12,.5,uv.x))*(1.-smoothstep(.22,.82,uv.y)),wide);
  o=vec4(mix(c,uPaper,veil*uVeil),1.); }`;

export function makeCloud(canvas) {
  const gl = canvas.getContext('webgl2', { antialias: false, alpha: false, powerPreference: 'high-performance' }); if (!gl) return null;
  const prog = (v, f) => { const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(h)); gl.attachShader(p, h); } gl.linkProgram(p);
    const u = {}; for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) { const n = gl.getActiveUniform(p, i).name; u[n] = gl.getUniformLocation(p, n); } return { p, u }; };
  const dots = prog(VS, FS), quad = prog(QVS, QFS), none = gl.createVertexArray(), sets = { street: [], city: [], rick: [] };
  const ct = gl.createTexture(), dt = gl.createTexture(), fb = gl.createFramebuffer(); let w = 0, h = 0;
  const size = (W, H) => { if (W === w && H === h) return; w = canvas.width = W; h = canvas.height = H;
    for (const [t, i, f, y] of [[ct, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE], [dt, gl.DEPTH_COMPONENT24, gl.DEPTH_COMPONENT, gl.UNSIGNED_INT]]) { gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, i, w, h, 0, f, y, null); for (const k of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, k, gl.NEAREST); for (const k of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, k, gl.CLAMP_TO_EDGE); }
    gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, ct, 0); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, dt, 0); };
  return { gl, sets, size,
    add(name, { buf, n }) { const vao = gl.createVertexArray(), b = gl.createBuffer(); gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, buf, gl.STATIC_DRAW);
      for (const [i, c, t, o] of [[0, 3, gl.UNSIGNED_SHORT, 0], [1, 4, gl.UNSIGNED_BYTE, 8], [2, 2, gl.UNSIGNED_BYTE, 12], [3, 4, gl.UNSIGNED_BYTE, 14]]) { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, c, t, false, 20, o); }
      gl.bindVertexArray(null); sets[name].push({ vao, n }); },
    draw(s) { // s: everything the page knows this frame
      gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.viewport(0, 0, w, h); gl.clearColor(...s.paper, 1); gl.enable(gl.DEPTH_TEST); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      gl.useProgram(dots.p); const u = dots.u, one = (k, v) => gl.uniform1f(u[k], v); gl.uniformMatrix4fv(u.uM, false, s.m); gl.uniform3fv(u.uEye, s.eye); gl.uniform3fv(u.uSun, s.sun); gl.uniform3f(u.uCut, s.power, 0, 0); gl.uniform3f(u.uHeart, 337.6, 137, 0);
      one('uDay', s.day); one('uNight', s.night); one('uTime', s.time); one('uPx', s.focal * h / 2); one('uExpo', s.expo); one('uSweep', s.sweep); one('uAz', s.az); one('uWave', s.wave);
      for (const [name, full] of [['street', s.streetN], ['city', s.cityN], ['rick', 0]]) { const list = sets[name]; if (!list.length || (name === 'rick' && !s.cart) || (name === 'city' && !s.far)) continue;
        gl.uniform3fv(u.uOrg, SPACES[name].org); one('uStep', SPACES[name].step); one('uRide', name === 'rick' ? 1 : 0); if (name === 'rick') gl.uniform4fv(u.uCart, s.cart);
        const share = name === 'rick' ? 1 : s.share * (name === 'city' ? s.far : 1), got = list.reduce((a, c) => a + c.n, 0) * share; one('uGrow', name === 'rick' ? 1.1 : s.dot * Math.min(3.2, Math.sqrt(full / got)));
        for (const c of list) { gl.bindVertexArray(c.vao); gl.drawArrays(gl.POINTS, 0, Math.floor(c.n * share)); } }
      gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.disable(gl.DEPTH_TEST); gl.useProgram(quad.p); gl.bindVertexArray(none); const v = quad.u;
      gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, ct); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, dt); gl.uniform1i(v.uC, 0); gl.uniform1i(v.uD, 1);
      gl.uniform3fv(v.uX, s.ax[0]); gl.uniform3fv(v.uU, s.ax[1]); gl.uniform3fv(v.uF, s.ax[2]); gl.uniform3fv(v.uSun, s.sun); gl.uniform3fv(v.uPaper, s.paper); gl.uniform3fv(v.uGround, s.ground); gl.uniform1f(v.uUp, Math.max(.5, s.eye[2])); gl.uniform2f(v.uFov, s.fx, s.focal); gl.uniform2f(v.uNF, s.near, s.back); gl.uniform2f(v.uSize, w, h);
      gl.uniform1f(v.uDay, s.day); gl.uniform1f(v.uNight, s.night); gl.uniform1f(v.uEdl, s.edl); gl.uniform1f(v.uVeil, s.veil); gl.uniform1f(v.uIn, s.air); gl.uniform1f(v.uShut, s.shut); gl.uniform1f(v.uR, s.pr > 1.4 ? 2 : 1); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.activeTexture(gl.TEXTURE0); } };
}
