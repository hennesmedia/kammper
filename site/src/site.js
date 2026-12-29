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

// savings slider
const c = document.querySelector('[data-calc]');
if (c) {
  const r = c.querySelector('input'), f = (n) => Math.round(n).toLocaleString('en-US');
  const go = () => {
    const m = +r.value, g = m / 1000 * c.dataset.gal;
    c.querySelector('[data-mi]').textContent = f(m);
    c.querySelector('[data-g]').textContent = f(g);
    c.querySelector('[data-usd]').textContent = '$' + f(g * c.dataset.gas);
  };
  r.addEventListener('input', go); go();
}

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
