const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px', threshold: 0.05 });
document.querySelectorAll('[data-r]').forEach((e) => io.observe(e));
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const vo = new IntersectionObserver((es) => es.forEach((e) => {
  if (calm) { e.target.controls = true; return; }
  if (e.isIntersecting) e.target.play().catch(() => { e.target.controls = true; }); else e.target.pause();
}), { threshold: 0.2 });
document.querySelectorAll('video[data-play]').forEach((v) => vo.observe(v));

// pictures at the top trade places
const pics = [...document.querySelectorAll('.hero picture')]; let i = 0;
if (pics.length > 1 && !calm) {
  pics.slice(1).forEach((p) => { p.querySelector('img').loading = 'eager'; });
  setInterval(() => {
    const n = (i + 1) % pics.length;
    if (document.hidden || !pics[n].querySelector('img').complete) return;
    pics[i].classList.remove('on'); pics[n].classList.add('on'); i = n;
    pics[n].closest('.hero').dataset.tone = pics[n].dataset.tone;
  }, 6000);
}

// savings tool, the same math as site/savings.py
document.querySelectorAll('[data-tool]').forEach((t) => {
  const D = JSON.parse(t.querySelector('script').textContent), $ = (s) => t.querySelector(s), f = (n) => Math.round(n).toLocaleString('en-US');
  const rig = (c, area, lb, mph = 65) => {
    const v = mph * 0.44704, p = 0.5 * 1.2 * area * v ** 3 / 745.7 + 0.012 * (c.curb + D.cargo + lb) * 4.448 * v / 745.7;
    const k = p * 0.7457 / 0.88 / mph + 0.8 / mph, r = (c.kwh || 0) / k;
    return { mpg: mph / (p / 0.85 * 0.45 / 6.1), kwh: k, range: r, stops: Math.max(0, Math.ceil((500 - 0.9 * r) / (0.7 * r))) };
  };
  const go = () => {
    const ev = t.dataset.kind === 'ev', c = D.v.find((q) => q.id === $(`[data-car=${t.dataset.kind}]`).value);
    const w = $('[data-w]').value, lb = D[w], mi = +$('[data-miles]').value, price = +$('[data-price]').value;
    const a = rig(c, D.area.o, D.full), b = rig(c, D.area.k, lb);
    const A = ev ? a.range : 1000 / a.mpg, B = ev ? b.range : 1000 / b.mpg, top = Math.max(A, B), bars = t.querySelectorAll('.bar'), unit = ev ? 'miles' : 'gallons';
    bars[0].style.setProperty('--w', `${A / top * 100}%`); bars[1].style.setProperty('--w', `${B / top * 100}%`);
    $('[data-mi]').textContent = f(mi); $('[data-a]').textContent = `${f(A)} ${unit}`; $('[data-b]').textContent = `${f(B)} ${unit}`;
    $('[data-head]').textContent = ev ? `${Math.round(b.range) - Math.round(a.range)} more miles on every charge` : `${Math.round(A) - Math.round(B)} gallons saved every 1,000 miles`;
    $('[data-f1]').textContent = ev ? 'Saved on public charging in a year' : 'Saved on gas in a year';
    $('[data-usd]').textContent = '$' + f(ev ? mi * (a.kwh - b.kwh) * D.kwh : mi * (1 / a.mpg - 1 / b.mpg) * price);
    $('[data-f2]').textContent = ev ? 'Charging stops on a 500 mile day' : 'Miles per gallon';
    $('[data-stops]').textContent = ev ? (a.stops === b.stops ? `${b.stops} either way` : `${b.stops}, not ${a.stops}`) : `${b.mpg.toFixed(1)}, not ${a.mpg.toFixed(1)}`;
    const room = c.tow - lb, about = f(Math.round(lb / 10) * 10), spare = f(Math.floor(room / 100) * 100);
    $('[data-fit]').textContent = room < -50 ? `No. This camper is about ${about} lb and its limit is ${f(c.tow)} lb.${{ full: ' Try traveling light.', off: ' Try the standard axles.', light: '' }[w]}`
      : room < 100 ? `Too close. This camper is about ${about} lb, right at its limit.`
      : /^Up to/.test(c.towtxt) ? `Yes, if yours has the top limit of ${f(c.tow)} lb.`
      : room < lb * 0.05 ? `Just barely, with only about ${spare} lb to spare.` : `Yes, with about ${spare} lb to spare.`;
  };
  t.querySelectorAll('[data-k]').forEach((q) => q.addEventListener('click', () => {
    t.dataset.kind = q.dataset.k;
    t.querySelectorAll('[data-k]').forEach((x) => x.setAttribute('aria-pressed', x === q));
    t.querySelectorAll('[data-car]').forEach((x) => { x.hidden = x.dataset.car !== q.dataset.k; });
    t.querySelectorAll('[data-only]').forEach((x) => { x.hidden = x.dataset.only !== q.dataset.k; });
    go();
  }));
  t.addEventListener('input', go); go();
});

// side graphics
document.querySelectorAll('[data-pick]').forEach((t) => t.querySelectorAll('[data-g]').forEach((q) => q.addEventListener('click', () => {
  t.querySelectorAll('[data-g]').forEach((x) => x.setAttribute('aria-pressed', x === q));
  t.querySelectorAll('[data-art]').forEach((x) => { x.hidden = x.dataset.art !== q.dataset.g; x.querySelector('img').loading = 'eager'; });
})));

// contact form
const fm = document.querySelector('form[data-contact]');
const note = (q) => {
  const d = Object.fromEntries(new FormData(q));
  if (!q.dataset.key) return d;
  const { website, about, ...rest } = d;   // website is the trap field for robots
  const topic = q.querySelector('#about').selectedOptions[0].textContent;
  return { access_key: q.dataset.key, subject: `Kammper: ${topic}`, from_name: 'Kammper website', botcheck: website, about: topic, ...rest };
};
if (fm) {
  const want = new URLSearchParams(location.search).get('about'), say = fm.querySelector('.form-say'), pick = fm.querySelector('#about');
  if ([...pick.options].some((q) => q.value === want)) pick.value = want;
  fm.addEventListener('submit', async (e) => {
    e.preventDefault();
    if (!fm.dataset.contact) { say.textContent = 'This is a preview, so the form does not send yet.'; return; }
    const b = fm.querySelector('button'); b.disabled = true; say.textContent = 'Sending';
    try {
      const r = await fetch(fm.dataset.contact, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(note(fm)) });
      if (!r.ok) throw new Error(r.status);
      fm.reset(); say.textContent = 'Thank you. Your note is on its way.';
    } catch { say.textContent = 'That did not go through. Please try again in a minute.'; }
    b.disabled = false;
  });
}

// phone menu closes when you tap away
document.addEventListener('click', (e) => document.querySelectorAll('.menu[open]').forEach((m) => { if (!m.contains(e.target) || e.target.closest('a')) m.open = false; }));

// look-down plan: switch pictures, turn pipes on, zoom and drag
document.querySelectorAll('[data-topview]').forEach((t) => {
  const st = t.querySelector('.tv-stage'), mv = t.querySelector('.tv-move'), all = (s) => [...t.querySelectorAll(s)];
  const base = () => (st.clientWidth < 740 ? 2.1 : 1);
  let z = base(), x = 0, y = 0;
  const put = (live) => {
    const w = mv.offsetWidth * z, h = mv.offsetHeight * z, mx = Math.max(0, (w - st.clientWidth) / 2), my = Math.max(0, (h - st.clientHeight) / 2);
    x = Math.min(mx, Math.max(-mx, x)); y = Math.min(my, Math.max(-my, y));
    mv.classList.toggle('live', !!live); st.classList.toggle('big', z > base() + 0.05);
    mv.style.transform = `translate(${x}px,${y}px) scale(${z})`; mv.style.setProperty('--k', 1 / z);
  };
  const zoom = (n, cx = 0, cy = 0, live) => { const o = z; z = Math.min(7, Math.max(base(), n)); x = cx - (cx - x) * z / o; y = cy - (cy - y) * z / o; put(live); };
  const at = (e) => { const r = st.getBoundingClientRect(); return [e.clientX - r.left - r.width / 2, e.clientY - r.top - r.height / 2]; };
  all('[data-to]').forEach((q) => q.addEventListener('click', () => {
    all('[data-to]').forEach((i) => i.setAttribute('aria-pressed', i === q)); st.classList.toggle('night', q.dataset.to === 'night'); st.classList.toggle('road', q.dataset.to === 'road'); mv.style.setProperty('--road', `${mv.offsetWidth * 53 / 400}px`);
    all('.tv-img').forEach((i) => { const on = i.dataset.see === q.dataset.to; if (on) i.querySelector('img').loading = 'eager'; i.classList.toggle('on', on); });
  }));
  all('[data-pipes]').forEach((q) => q.addEventListener('click', () => {
    const on = q.getAttribute('aria-pressed') !== 'true'; q.setAttribute('aria-pressed', on); t.querySelector(`[data-pipe=${q.dataset.pipes}]`).classList.toggle('on', on);
    mv.classList.toggle('xray', !!t.querySelector('[data-pipes][aria-pressed=true]'));
  }));
  all('[data-toggle]').forEach((q) => q.addEventListener('click', () => {
    const on = q.getAttribute('aria-pressed') !== 'true'; q.setAttribute('aria-pressed', on);
    if (q.dataset.toggle === 'size') t.querySelector('[data-size]').classList.toggle('on', on); else { mv.classList.toggle('nopins', !on); if (!on) card(); }
  }));
  const card = (n) => { all('[data-card]').forEach((c) => { c.hidden = c.dataset.card !== n; }); all('.pin').forEach((p) => p.classList.toggle('on', p.dataset.pin === n)); };
  all('.pin').forEach((p) => p.addEventListener('click', () => {
    if (p.classList.contains('on')) { card(); z = base(); x = y = 0; put(); return; }
    card(p.dataset.pin); z = base() * 2.3;
    x = (50 - parseFloat(p.style.left)) / 100 * mv.offsetWidth * z; y = (50 - parseFloat(p.style.top)) / 100 * mv.offsetHeight * z; put();
  }));
  all('[data-z]').forEach((q) => q.addEventListener('click', () => zoom(z * (q.dataset.z === '1' ? 1.5 : 1 / 1.5))));
  st.addEventListener('wheel', (e) => { if (!e.ctrlKey && !e.metaKey && z <= base() + 0.05) return; e.preventDefault(); zoom(z * Math.exp(-e.deltaY / 400), ...at(e), true); }, { passive: false });
  st.addEventListener('dblclick', (e) => { if (!e.target.closest('button')) zoom(z * 1.8, ...at(e)); });
  st.addEventListener('keydown', (e) => { const k = { ArrowLeft: [60, 0], ArrowRight: [-60, 0], ArrowUp: [0, 60], ArrowDown: [0, -60] }[e.key]; if (k && z > 1) { e.preventDefault(); x += k[0]; y += k[1]; put(); } else if (e.key === '+' || e.key === '=') zoom(z * 1.5); else if (e.key === '-') zoom(z / 1.5); });
  const P = new Map(); let gap = 0;
  st.addEventListener('pointerdown', (e) => { if (e.target.closest('button')) return; P.set(e.pointerId, [e.clientX, e.clientY]); st.setPointerCapture(e.pointerId); gap = 0; });
  st.addEventListener('pointermove', (e) => {
    const o = P.get(e.pointerId); if (!o) return;
    P.set(e.pointerId, [e.clientX, e.clientY]);
    if (P.size === 1) { x += e.clientX - o[0]; y += e.clientY - o[1]; put(true); return; }
    const [a, b] = [...P.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]);
    if (gap) zoom(z * d / gap, ...at({ clientX: (a[0] + b[0]) / 2, clientY: (a[1] + b[1]) / 2 }), true);
    gap = d;
  });
  ['pointerup', 'pointercancel'].forEach((n) => st.addEventListener(n, (e) => { P.delete(e.pointerId); gap = 0; }));
  addEventListener('resize', () => { z = Math.max(z, base()); put(true); }); put(true);
});

// pictures you flip between with buttons
document.querySelectorAll('[data-flip]').forEach((t) => {
  t.querySelectorAll('[data-go]').forEach((q) => q.addEventListener('click', () => {
    t.querySelectorAll('[data-go]').forEach((i) => i.setAttribute('aria-pressed', i === q));
    t.querySelectorAll('[data-on]').forEach((i) => { const on = i.dataset.on === q.dataset.go; i.classList.toggle('on', on); if (i.tagName === 'P') i.hidden = !on; });
  }));
});

// 3D viewer loads when it is close to the screen
const v = document.querySelector('.viewer .v-stage')?.closest('.viewer');
if (v) {
  const base = new URL('.', import.meta.url).href;
  const o = new IntersectionObserver(async ([e]) => {
    if (!e.isIntersecting) return;
    o.disconnect();
    try { const m = await import('./viewer.js'); window.kam = await m.start(v, base); }
    catch (err) { console.error(err); v.querySelector('.v-note').textContent = 'The 3D view could not load on this device.'; }
  }, { rootMargin: '400px' });
  o.observe(v);
}

// the launch film: opens over the whole screen and plays with sound; Esc or the X closes it
{ const go = document.querySelector('[data-film]'), box = document.querySelector('dialog.film');
  if (go && box && box.showModal) { const v = box.querySelector('video');
    go.addEventListener('click', (e) => { if (e.metaKey || e.ctrlKey || e.shiftKey) return; e.preventDefault(); box.showModal(); v.play().catch(() => {}); });
    box.querySelector('.film-x').addEventListener('click', () => box.close());
    box.addEventListener('close', () => { v.pause(); dispatchEvent(new Event('resize')); }); } }      // the resize wakes the lake picture again

// home: the big logo shrinks, fades a little on the way, and lands on the small one in the menu bar
{ const big = document.querySelector('.biglogo'), bar = document.querySelector('.top'), small = bar && bar.querySelector('.logo svg');
  if (big && small) { let a, z, dist, raf = 0;
    const put = () => { raf = 0; const p = Math.min(1, Math.max(0, scrollY / dist)), on = p >= 1; bar.classList.toggle('solid', on); big.style.visibility = on ? 'hidden' : '';
      if (calm) { big.style.opacity = 1 - p; return; }
      const k = 1 + (z.width / a.width - 1) * p; big.style.opacity = 1 - .5 * Math.sin(Math.PI * p);
      big.style.transform = p ? `translate(${(z.left - a.left) * p}px,${(z.top - a.top) * p + Math.min(scrollY, dist)}px) scale(${k})` : ''; };
    const size = () => { big.style.transform = ''; const b = big.getBoundingClientRect(); a = { left: b.left, top: b.top + scrollY, width: b.width, bottom: b.bottom + scrollY }; z = small.getBoundingClientRect(); dist = Math.max(80, a.bottom - z.bottom); put(); };      // the logo's foot climbs as fast as the page, so the words never run into it
    addEventListener('scroll', () => { raf ||= requestAnimationFrame(put); }, { passive: true }); addEventListener('resize', size); document.fonts.ready.then(size); size(); } }
