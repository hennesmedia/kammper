// The living hero: one camp through a whole day. Each scene is held a few seconds with the fire and water moving, then fades slowly into the next. Starts at the visitor's own time.
(() => {
  const box = document.querySelector('[data-day]'); if (!box) return;
  const cv = box.querySelector('canvas'), gl = cv.getContext('webgl', { antialias: false, alpha: false }), dir = box.dataset.day;
  const btn = box.querySelector('[data-play]');
  if (!gl) return;
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const FS = `precision highp float; varying vec2 uv_; uniform sampler2D a,b,l,m,l2; uniform float mixv,la,lb,t,dark,moonOn,fire,fireb; uniform vec2 moon;
  float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);} float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
  void main(){ float my=mod(max(-uv_.y,0.),.8); vec2 uv=vec2(uv_.x,uv_.y<0.?(my<.4?my:.8-my):uv_.y); vec3 k=texture2D(m,uv).rgb; if(uv_.y<.002) k=vec3(0.,0.,1.); vec2 p=uv; float wob=(n(vec2(uv.x*60.,uv.y*260.-t*1.1))-.5)*k.g; p.x+=wob*.0035; p.y+=wob*.0022;
    vec2 q=uv; float fl=smoothstep(.052,.012,abs(uv.x-.157))*smoothstep(.955,.93,uv.y)*smoothstep(.70,.80,uv.y); float up=1.-smoothstep(.80,.93,uv.y);
    q.x+=(n(vec2(uv.x*38.,uv.y*22.+t*3.6))-.5)*.013*fl*(.35+up); q.y+=(n(vec2(uv.x*30.+9.,uv.y*18.+t*4.4))-.5)*.02*fl*(.35+up);
    vec3 c=texture2D(a,p).rgb, c2=texture2D(b,p).rgb; float on=step(.001,fl); vec2 q1=(mix(uv,q,on*fire)-vec2(0.,.55))/.45, q2=(mix(uv,q,on*fireb)-vec2(0.,.55))/.45;
    float inb=uv.x<.45&&uv.y>.55&&uv_.y>=0.?1.:0.; vec4 A=texture2D(l,clamp(q1,.001,.999)), B=texture2D(l2,clamp(q2,.001,.999)); c=mix(mix(c,A.rgb,A.a*la*inb),mix(c2,B.rgb,B.a*lb*inb),mixv);
    float glow=(n(vec2(t*5.,3.))*.6+n(vec2(t*11.,7.))*.4-.5), near=exp(-pow((uv.x-.157)/.17,2.)-pow((uv.y-.9)/.12,2.)); c*=1.+glow*.34*near*mix(fire*la,fireb*lb,mixv); float lu=dot(c,vec3(.33));
    float st=smoothstep(.30,.6,lu)*k.b*smoothstep(.7,1.,dark); c*=1.-st*.55*n(uv*vec2(300.,170.)+vec2(t*1.6,t*.7));
    vec2 d=(uv_-moon)*vec2(1.7931,1.); float r=length(d)/.027; float disc=smoothstep(1.,.93,r); float mar=.80+.2*n(d*95.+4.)-.16*smoothstep(.45,.75,n(d*52.+11.)); vec3 mc=vec3(1.,.97,.89)*mar;
    c=mix(c,mc,disc*k.b*moonOn); c+=vec3(.55,.62,.8)*exp(-max(r-1.,0.)*.75)*.20*k.b*moonOn*(1.-disc);
    float glit=smoothstep(.035,.0,abs(uv.x-moon.x))*k.g*smoothstep(.52,.86,n(vec2(uv.x*90.,uv.y*330.-t*1.6))); c+=vec3(.75,.78,.85)*glit*.42*moonOn*(1.-mix(A.a*la,B.a*lb,mixv)*inb);
    gl_FragColor=vec4(c,1.); }`;
  const VS = 'attribute vec2 v; varying vec2 uv_; uniform vec4 fit; void main(){ uv_=(v*.5+.5)*fit.xy+fit.zw; uv_.y=1.-uv_.y; gl_Position=vec4(v,0.,1.); }';
  const sh = (k, s) => { const o = gl.createShader(k); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o)); return o; };
  const P = gl.createProgram(); gl.attachShader(P, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(P, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(P); gl.useProgram(P);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.bindAttribLocation(P, 0, 'v'); gl.vertexAttribPointer(gl.getAttribLocation(P, 'v'), 2, gl.FLOAT, false, 0, 0);
  const U = (k) => gl.getUniformLocation(P, k), u = Object.fromEntries(['a', 'b', 'l', 'm', 'l2', 'mixv', 'la', 'lb', 'fireb', 't', 'dark', 'moonOn', 'fire', 'moon', 'fit'].map((k) => [k, U(k)]));
  ['a', 'b', 'l', 'm', 'l2'].forEach((k, i) => gl.uniform1i(u[k], i));
  const T = {}; const load = (k, f) => (T[k] ||= new Promise((ok, no) => { const im = new Image(); im.onload = () => { const x = gl.createTexture(); gl.activeTexture(gl.TEXTURE5); gl.bindTexture(gl.TEXTURE_2D, x); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im); [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]].forEach(([a, b]) => gl.texParameteri(gl.TEXTURE_2D, a, b)); T[k].tex = x; ok(x); }; im.onerror = no; im.src = `${dir}${f || k + '.webp'}`; }));
  // the day: [hour, light, who is there]
  const S = [[5.5, 'sunrise', 'deer1'], [6, 'sunrise', 'deer2'], [6.5, 'sunrise', 'deer3'], [7.75, 'morning', 'coffee1'], [8.5, 'morning', 'coffee2'], [11, 'noon', 'kids1'], [12, 'noon', 'kids2'], [13, 'noon', 'kids3'], [14.5, 'noon', 'kids4'], [17, 'golden', 'bikes1'], [17.5, 'golden', 'bikes2'], [18, 'golden', 'bikes3'], [19.5, 'sunset', 'supper1'], [20, 'sunset', 'supper2'], [20.5, 'sunset', 'supper3'], [22, 'night', 'fire1'], [22.5, 'night', 'fire3'], [23, 'night', 'fire2'], [26, 'night', '']];
  const ez = (x) => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); }, HOLD = 3200, FADE = 1800;
  const ask = new URLSearchParams(location.search).get('h'), d0 = new Date(), h0 = ask === null ? d0.getHours() + d0.getMinutes() / 60 : +ask;
  const far = (s) => { const d = Math.abs(s[0] % 24 - h0); return Math.min(d, 24 - d); };
  let at = S.reduce((b, s, i) => (far(s) < far(S[b]) ? i : b), 0), play = !calm && ask === null, seen = true, fade = 0, held = 0, clock = 0, last = 0, raf = 0;
  const parts = (s) => [s[1], s[2]].filter(Boolean), has = (s) => parts(s).every((k) => T[k] && T[k].tex);
  function size() { const r = Math.min(devicePixelRatio || 1, 2), w = Math.round(cv.clientWidth * r), g = Math.round(cv.clientHeight * r), k = Math.min(1, 2048 / w); cv.width = w * k; cv.height = g * k; gl.viewport(0, 0, cv.width, cv.height);
    const ca = w / g, ia = 2048 / 1142, tall = ca < 1, fx = tall ? Math.max(.62, ca / ia) : Math.min(1, ca / ia), fy = tall ? fx * ia / ca : Math.min(1, ia / ca), px = tall ? .3 : .5; gl.uniform4f(u.fit, fx, fy, (1 - fx) * px, 0); }      // the ground always shows; a wide window loses sky, a phone loses some of the sides and gets more sky
  const wake = () => { if (!raf) { last = 0; raf = requestAnimationFrame(draw); } };
  function draw(ms) {
    raf = 0; if (!seen || document.hidden || document.querySelector('dialog.film[open]')) return;
    if (last && ms - last < 30) { raf = requestAnimationFrame(draw); return; }      // about 30 pictures a second is plenty
    const dt = last ? Math.min(100, ms - last) : 0, A = S[at], B = S[(at + 1) % S.length]; last = ms;
    if (!has(A) || !T.mask.tex) { raf = requestAnimationFrame(draw); return; }
    const run = play || fade > 0;      // a pause during a fade lets the fade finish first, so nobody is left half there
    if (run) { clock += dt / 1000; if (fade > 0) fade += dt / FADE; else if ((held += dt) > HOLD && has(B)) fade = .001; if (fade >= 1) { at = (at + 1) % S.length; fade = 0; held = 0; raf = requestAnimationFrame(draw); return; } }
    const mx = ez(fade), tex = (k) => T[k || 'mask'].tex, C = fade > 0 ? B : A, hot = (s) => (/supper|fire/.test(s[2]) ? 1 : 0), dkA = +(A[1] === 'night'), dkB = +(C[1] === 'night');
    [tex(A[1]), tex(C[1]), tex(A[2]), T.mask.tex, tex(C[2])].forEach((x, j) => { gl.activeTexture(gl.TEXTURE0 + j); gl.bindTexture(gl.TEXTURE_2D, x); });
    const to = C[0] < A[0] ? C[0] + 24 : C[0], mv = ((A[0] + (to - A[0]) * mx + 4) % 24) / 10;      // moon: up at 8 pm, down at 6 am
    gl.uniform1f(u.mixv, mx); gl.uniform1f(u.la, A[2] ? 1 : 0); gl.uniform1f(u.lb, C[2] ? 1 : 0); gl.uniform1f(u.fire, hot(A)); gl.uniform1f(u.fireb, hot(C)); gl.uniform1f(u.t, clock % 1000); gl.uniform1f(u.dark, dkA + (dkB - dkA) * mx);
    gl.uniform2f(u.moon, (innerWidth < 740 ? .08 + .62 * mv : .60 + .34 * mv), .50 - .40 * Math.sin(Math.PI * Math.min(1, mv))); gl.uniform1f(u.moonOn, mv < 1 ? ez(mv * 9) * ez((1 - mv) * 9) : 0);
    gl.drawArrays(gl.TRIANGLES, 0, 3); box.classList.add('live'); window.dayAt = `${A[2] || 'empty'}${fade ? '>' : ''}`;
    if (run) raf = requestAnimationFrame(draw);
  }
  const face = () => { btn.classList.toggle('off', !play); btn.setAttribute('aria-label', play ? 'Pause the moving picture' : 'Play the moving picture'); };
  btn.addEventListener('click', () => { play = !play; face(); wake(); });
  new IntersectionObserver(([e]) => { seen = e.isIntersecting; if (seen) wake(); }).observe(box);      // rests while it is off the screen
  document.addEventListener('visibilitychange', () => { if (!document.hidden) wake(); }); addEventListener('resize', () => { size(); wake(); });
  size(); face(); load('mask', 'mask.png');
  const get = (s) => Promise.all(parts(s).map((k) => load(k))).catch(() => {});      // this scene first, then the rest in order
  (async () => { for (let i = 0; i < S.length; i++) await get(S[(at + i) % S.length]); })();
  wake();
})();
