'use strict';
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)], clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ease = t => t * t * (3 - 2 * t);
const phone = Math.min(screen.width, screen.height) < 700, SET = phone ? 'p' : 'd', K = phone ? 2 / 3 : 1, calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
const swatch = (k, o) => k === 'metal' ? ['linear-gradient(115deg,#8f8a82,#dedad3 45%,#8b867e)', 'linear-gradient(115deg,#141414,#4a4a4a 45%,#151515)', 'linear-gradient(115deg,#5e4928,#b59a68 45%,#5f4a2a)', 'linear-gradient(115deg,#a07f45,#f1d9a4 45%,#a17f46)'][o] : `url(sw/${k}${o}.webp)`;

/* ---------- picks: one set for the house, kept in this browser ---------- */
let pick = { ...LOOKS[0][1] };
try { const s = JSON.parse(localStorage.getItem('elegance-picks')); for (const k in pick) if (Number.isInteger(s?.[k]) && PARTS[k][1][s[k]]) pick[k] = s[k]; } catch {}
const listeners = [];
// Lenis smooths the wheel; phones keep their own touch scrolling
const lenis = calm ? null : new Lenis({ lerp: .085, wheelMultiplier: .9 }), go = (y, soft) => lenis ? lenis.scrollTo(y, soft ? { duration: 1.6 } : { immediate: true, force: true }) : scrollTo(0, y);
if (lenis) { gsap.ticker.add(t => lenis.raf(t * 1000)); gsap.ticker.lagSmoothing(0); }
function choose(p) { pick = { ...pick, ...p }; try { localStorage.setItem('elegance-picks', JSON.stringify(pick)); } catch {} listeners.forEach(f => f()); }
const isLook = i => Object.keys(pick).every(k => pick[k] === LOOKS[i][1][k]);

/* ---------- room pictures ---------- */
const files = {}, image = src => files[src] ??= new Promise((ok, no) => { const i = new Image(); i.onload = () => (i.decode ? i.decode().catch(() => {}) : Promise.resolve()).then(() => ok(i)); i.onerror = () => { delete files[src]; no(Error(src)); }; i.src = src; });
const base = r => image(`rooms/${SET}/${r}.webp`), layer = (r, k, o) => image(`rooms/${SET}/${r}-${k}-${o}.webp`);
class Room { // the still picture at a stop, with its finishes fading from one to the next
  constructor(id) { this.id = id; this.now = {}; this.img = null; }
  async load() { if (this.img || this.loading) return; this.loading = true; try { this.img = await base(this.id); for (const k in BOX[this.id]) this.set(k, pick[k], true); } catch (e) { console.warn(e); } this.loading = false; }
  sync() { if (this.img) for (const k in BOX[this.id]) this.set(k, pick[k]); }
  async set(k, o, instant) {
    const L = this.now[k] ??= []; L.want = o; let im = null; if (o) try { im = await layer(this.id, k, o); } catch { return; }
    if (L.want !== o || L.at(-1)?.o === o || (!L.length && !o)) return;
    L.push({ o, im, t: instant || calm ? -1e9 : performance.now() }); this.busy = true; kick();
  }
  draw(c, x, y, w, h, now) {
    c.drawImage(this.img, x, y, w, h); this.busy = false;
    for (const k of ORDER) { const L = this.now[k], b = BOX[this.id][k]; if (!L?.length || !b) continue;
      const top = L.at(-1), a = ease(clamp((now - top.t) / 420)), old = L.length > 1 ? L.at(-2) : null; const s = w / 1920, put = im => c.drawImage(im, x + b[0] * s, y + b[1] * s, b[2] * s, b[3] * s);
      if (a < 1) this.busy = true; else if (L.length > 1) L.splice(0, L.length - 1);
      if (a < 1 && old?.im) { c.globalAlpha = top.im ? 1 : 1 - a; put(old.im); }
      if (top.im) { c.globalAlpha = a; put(top.im); } c.globalAlpha = 1; }
  }
}
const ROOMS = Object.fromEntries(STOPS.map(s => [s.id, new Room(s.id)]));

/* ---------- the walk: scroll distance to film frame ---------- */
const HOLD = 1.15, RATE = 78, LAST = 1097, SEG = []; { let f = 0, y = 0; for (const s of STOPS) { const l = (s.f - f) / RATE; SEG.push({ y0: y, y1: y + l, f0: f, f1: s.f }); y += l; SEG.push({ y0: y, y1: y + HOLD, f0: s.f, f1: s.f, s }); s.y = y; y += HOLD; f = s.f; } }
const LEN = SEG.at(-1).y1, walk = $('#walk'), stage = $('#stage'), cv = $('#film'), cx = cv.getContext('2d', { alpha: false }), tiny = document.createElement('canvas'), tx = tiny.getContext('2d'); tiny.width = 10; tiny.height = 14;
walk.style.height = `calc(${LEN} * 100vh + 100vh)`; if (CSS.supports('height', '100svh')) walk.style.height = `calc(${LEN} * 100svh + 100svh)`;
let W = 0, H = 0, pos = 0, target = 0, at = null, shown = null, glow = 0, raf = 0, dirty = true, first = null, tall = false, view = [0, 0, 1, 1];
const caps = $$('.cap').map(e => ({ e, a: +e.dataset.a, b: +e.dataset.b }));
const film = new Film(SET, p => { $('#load i').style.transform = `scaleX(${p})`; if (p >= 1) $('#load').style.opacity = 0; kick(); });
image('film/first.webp').then(i => { first = i; dirty = true; kick(); }, () => {});
function size() { W = stage.clientWidth; H = stage.clientHeight; const d = Math.min(devicePixelRatio || 1, phone ? 2.5 : 2, 2560 / W); cv.width = Math.round(W * d); cv.height = Math.round(H * d); cx.setTransform(d, 0, 0, d, 0, 0); cx.imageSmoothingQuality = 'high'; tall = W / H < 1.15; dirty = true; read(); kick(); }
function read() { if (!W) return; const y = clamp(scrollY / H, 0, LEN), s = SEG.find(q => y <= q.y1) || SEG.at(-1); target = s.f0 + (s.f1 - s.f0) * clamp((y - s.y0) / (s.y1 - s.y0)); at = s.s && y > s.y0 + .02 && y < s.y1 - (s.s === STOPS.at(-1) ? -1 : .04) ? s.s : null; }
function place(f) { // where the picture goes. wide screens: fill. tall phones: big while walking, the whole room at a stop
  let w, h, y; if (!tall) { const k = Math.max(W / 16, H / 9); w = 16 * k; h = 9 * k; y = (H - h) / 2; }
  else { const n = Math.min(...STOPS.map(s => Math.abs(s.f - f))), q = ease(clamp(1 - (n - 2) / 40)), whole = W * 9 / 16 * (W < 600 ? 1.1 : 1), walkH = Math.max(whole, Math.min(H * .6, whole * 2)); h = walkH + (whole - walkH) * q; w = h * 16 / 9; y = H * (.44 + .035 * q) - h / 2; }
  return [(W - w) / 2, y, w, h]; }
function paint(now) {
  const v = view = place(pos), room = shown && ROOMS[shown.id], im = film.get(pos) || first; if (!im) return;
  if (tall) { tx.globalAlpha = 1; tx.drawImage(im, 0, 0, 10, 14); cx.filter = 'none'; cx.drawImage(tiny, -W * .15, -H * .1, W * 1.3, H * 1.2); cx.fillStyle = 'rgba(11,13,15,.7)'; cx.fillRect(0, 0, W, H); }
  cx.drawImage(im, ...v);
  if (room?.img && glow > .001) { cx.globalAlpha = 1; if (glow < 1) { const o = off(); room.draw(o.c, ...v.map(n => n), now); cx.globalAlpha = glow; cx.setTransform(1, 0, 0, 1, 0, 0); cx.drawImage(o.e, 0, 0); cx.setTransform(cv.width / W, 0, 0, cv.height / H, 0, 0); cx.globalAlpha = 1; } else room.draw(cx, ...v, now); }
}
let offc; function off() { offc ??= (() => { const e = document.createElement('canvas'); return { e, c: e.getContext('2d') }; })(); if (offc.e.width !== cv.width || offc.e.height !== cv.height) { offc.e.width = cv.width; offc.e.height = cv.height; } offc.c.setTransform(cv.width / W, 0, 0, cv.height / H, 0, 0); offc.c.clearRect(0, 0, W, H); return offc; }
let last = 0; function tick(now) {
  raf = 0; const dt = Math.min(50, now - last || 16); last = now; if (scrollY > LEN * H + H * 1.2 || $('#v-home').hidden) return;
  const d = target - pos; pos = Math.abs(d) < .06 || calm ? target : pos + d * (1 - Math.exp(-dt / (phone ? 95 : 45))); film.seek(pos);
  const here = at && Math.abs(pos - at.f) < .5 ? at : null; if (here && here !== shown && glow < .02) { shown = here; ROOMS[here.id].load().then(() => { dirty = true; kick(); }); }
  const up = here && here === shown && ROOMS[here.id].img && film.shown === here.f; const g0 = glow; glow = clamp(glow + (up ? 1 : -1) * dt / (up ? 260 : 130)); if (!here && shown && Math.abs(pos - shown.f) > 3) glow = 0; if (glow === 0 && !here) shown = null;
  panel(at && Math.abs(pos - at.f) < 6 && scrollY < (LEN + .3) * H ? at : null);
  for (const c of caps) { const on = pos > c.a && pos < c.b; if (on !== c.on) { c.on = on; c.show?.(on, pos < c.b); } }
  paint(now); film.dirty = dirty = false;
  if (Math.abs(target - pos) > .001 || glow !== g0 || (up && glow < 1) || (shown && ROOMS[shown.id].busy) || film.busy || film.dirty || (film.mode && film.shown !== Math.round(pos) && !film.failed)) kick();
}
function kick() { if (!raf) raf = requestAnimationFrame(tick); }
addEventListener('scroll', () => { read(); lit(); kick(); }, { passive: true }); addEventListener('resize', size); new ResizeObserver(size).observe(stage);

/* ---------- finish picker ---------- */
let nameIn = t => { $('#rname').textContent = t; }; let open = null, part = null; const roomEl = $('#room'), tabs = $('#tabs'), opts = $('#opts'); let hideT = 0;
function panel(s) {
  if (s === open) return; open = s; clearTimeout(hideT); $$('#rail button').forEach((b, i) => STOPS[i] === s ? b.setAttribute('aria-current', 'true') : b.removeAttribute('aria-current'));
  if (!s) { roomEl.classList.remove('on'); stage.classList.remove('in'); hideT = setTimeout(() => { roomEl.hidden = true; }, 420); return; }
  roomEl.hidden = false; nameIn(s.name); tabs.innerHTML = s.parts.map((k, i) => `<button role="tab" id="tab-${k}" data-k="${k}">${PARTS[k][0]}</button>`).join('') + '<button role="tab" id="tab-look" data-k="look">Whole look</button>'; tab(s.parts[0]); void roomEl.offsetWidth; roomEl.classList.add('on'); stage.classList.add('in');
  const n = STOPS[STOPS.indexOf(s) + 1]; if (n) ROOMS[n.id].load();
}
function tab(k) { part = k; [...tabs.children].forEach(b => { const on = b.dataset.k === k; b.setAttribute('aria-selected', on); if (on) tabs.scrollTo({ left: b.offsetLeft - tabs.offsetLeft - 40, behavior: calm ? 'auto' : 'smooth' }); });
  opts.innerHTML = (k === 'look' ? LOOKS.map((l, i) => [l[0], `url(gallery/${open.id}${i}.webp)`]) : PARTS[k][1].map((n, o) => [n, swatch(k, o)])).map(([n, bg], o) => `<button data-o="${o}"><i style="background-image:${bg}"></i>${n}</button>`).join(''); marks();
  if (k !== 'look' && open) for (let o = 1; o < PARTS[k][1].length; o++) layer(open.id, k, o).catch(() => {}); }
function marks() { [...opts.children].forEach((b, o) => b.setAttribute('aria-pressed', part === 'look' ? isLook(o) : pick[part] === o)); }
tabs.onclick = e => { const b = e.target.closest('button'); if (b) tab(b.dataset.k); };
tabs.onkeydown = e => { const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (!d) return; const n = tabs.children[([...tabs.children].indexOf(document.activeElement) + d + tabs.children.length) % tabs.children.length]; n.focus(); tab(n.dataset.k); };
opts.onclick = e => { const b = e.target.closest('button'); if (!b) return; const o = +b.dataset.o; choose(part === 'look' ? LOOKS[o][1] : { [part]: o }); };
listeners.push(() => { if (open) marks(); for (const r of Object.values(ROOMS)) r.sync(); kick(); });
// tap the cabinet, wall or floor itself
const maps = {}, map = r => maps[r] ??= image(`rooms/${r}-map.png`).then(i => { const c = document.createElement('canvas'); c.width = 320; c.height = 180; const x = c.getContext('2d'); x.drawImage(i, 0, 0); const d = x.getImageData(0, 0, 320, 180).data; return (u, v) => { for (const q of [0, 3, 6]) for (const [a, b] of q ? [[q, 0], [-q, 0], [0, q], [0, -q]] : [[0, 0]]) { const X = Math.round(u * 320 + a), Y = Math.round(v * 180 + b); if (X < 0 || Y < 0 || X > 319 || Y > 179) continue; const k = ORDER[Math.round(d[(Y * 320 + X) * 4] / 25) - 1]; if (k) return k; } return null; }; });
const hit = async e => { if (!open || !shown) return null; const s = open, m = await map(s.id), k = m((e.clientX - view[0]) / view[2], (e.clientY - view[1]) / view[3]); return s === open && k && s.parts.includes(k) ? k : null; };
cv.addEventListener('click', async e => { const k = await hit(e); if (!k) return; if (part !== k) tab(k); choose({ [k]: (pick[k] + 1) % PARTS[k][1].length }); });
cv.addEventListener('pointermove', async e => { if (e.pointerType === 'mouse') cv.style.cursor = await hit(e) ? 'pointer' : ''; });
// room list on the side
const rail = $('#rail'); rail.innerHTML = STOPS.map(s => `<button><span>${s.name}</span><i></i></button>`).join(''); rail.onclick = e => { const i = [...rail.children].indexOf(e.target.closest('button')); if (i >= 0) go((STOPS[i].y + HOLD * .45) * H, true); };

/* ---------- your home ---------- */
const rooms = $('#rooms'); rooms.innerHTML = STOPS.map(s => `<article><div class="card"><canvas width="1280" height="720" role="img" aria-label="${s.name}"></canvas><div class="cp"><h3>${s.name}</h3><p></p></div></div></article>`).join('');
let near = false; const cards = STOPS.map((s, i) => { const f = rooms.children[i], c = f.querySelector('canvas'); return { s, x: c.getContext('2d'), t: f.querySelector('p') }; }).concat({ s: STOPS[1], x: $('#mine').getContext('2d') });
async function card(q) { const job = q.job = {}; if (q.t) q.t.textContent = q.s.parts.map(k => PARTS[k][1][pick[k]]).join(', '); if (!near) return; try { const ks = ORDER.filter(k => BOX[q.s.id][k] && pick[k]), [b, ...L] = await Promise.all([base(q.s.id), ...ks.map(k => layer(q.s.id, k, pick[k]))]); if (q.job !== job) return; const cw = q.x.canvas.width; q.x.drawImage(b, 0, 0, cw, cw * 9 / 16); ks.forEach((k, i) => { const z = BOX[q.s.id][k].map(n => n * cw / 1920); q.x.drawImage(L[i], z[0], z[1], z[2], z[3]); }); } catch (e) { console.warn(e); } }
const looksIn = (el, fn, on) => { el.innerHTML = LOOKS.map(l => `<button>${l[0]}</button>`).join(''); [...el.children].forEach((b, i) => { b.onclick = () => fn(i); }); const m = () => [...el.children].forEach((b, i) => b.setAttribute('aria-pressed', on(i))); m(); return m; };
const m1 = looksIn($('#looks'), i => choose(LOOKS[i][1]), isLook); listeners.push(() => { m1(); cards.forEach(card); picks(); });
new IntersectionObserver((e, o) => { if (e.some(x => x.isIntersecting)) { near = true; o.disconnect(); cards.forEach(card); } }, { rootMargin: '1500px' }).observe($('#say'));
let opened = 0; const lit = () => { const over = e => { const r = e.getBoundingClientRect(); return r.top < 45 && r.bottom > 45; }; document.body.classList.toggle('lit', !$('#v-home').hidden && ((over($('#home')) && (tall || opened < .8)) || over(rooms))); document.body.classList.toggle('ink', !$('#v-home').hidden && over($('#say'))); };

/* ---------- gallery and contact ---------- */
let gl = 0; const grid = $('#grid'), big = $('#big'), order = ['k', 'l', 'm', 'b', 't', 'u'];
function gallery() { const L = [['street', 'The street']].concat(order.map(r => [r + gl, STOPS.find(s => s.id === r).name])); grid.innerHTML = L.map(([f, n]) => `<button data-f="${f}"><img src="gallery/${f}.webp" alt="${n}${f === 'street' ? '' : ', ' + LOOKS[gl][0] + ' look'}" loading="lazy" width="1920" height="1080"><span>${n}</span></button>`).join(''); }
const m2 = looksIn($('#glooks'), i => { gl = i; m2(); gallery(); shown2(); }, i => i === gl);
grid.onclick = e => { const b = e.target.closest('button'); if (!b) return; const i = big.querySelector('img'); i.src = `gallery/${b.dataset.f}.webp`; i.alt = b.querySelector('img').alt; big.showModal(); lenis?.stop(); }; big.onclick = () => big.close(); big.onclose = () => lenis?.start(); let shown2 = () => {};
const lines = () => Object.keys(PARTS).map(k => [PARTS[k][0], PARTS[k][1][pick[k]]]); function picks() { $('#picks').innerHTML = lines().map(([a, b]) => `<div><dt>${a}</dt><dd>${b}</dd></div>`).join(''); }
$('#copy').onclick = async () => { const t = 'My Elegance home\n' + lines().map(l => l.join(': ')).join('\n'); try { await navigator.clipboard.writeText(t); $('#copied').textContent = 'Copied.'; } catch { $('#copied').textContent = 'Copying is blocked here. Take a screenshot instead.'; } setTimeout(() => { $('#copied').textContent = ''; }, 4000); };

/* ---------- pages ---------- */
let was = '', homeY = 0; function route() {
  const h = location.hash.slice(1), v = h === 'gallery' || h === 'contact' ? h : 'home', prev = was; if (prev === 'home') homeY = lastHome; was = v;
  for (const n of ['home', 'gallery', 'contact']) $('#v-' + n).hidden = n !== v; $$('header nav a').forEach(a => a.getAttribute('href') === '#' + (v === 'home' ? 'walk' : v) ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'));
  document.body.classList.toggle('page', v !== 'home'); if (v === 'gallery') gallery(); if (v === 'contact') picks(); if (v !== prev && prev) document.getElementById('v-' + v).animate?.([{ opacity: 0 }, { opacity: 1 }], { duration: calm ? 0 : 500 });
  lenis?.resize(); ScrollTrigger.refresh(); if (v !== 'home') go(0); else if (h === 'home') go($('#home').getBoundingClientRect().top + scrollY); else if (prev && prev !== 'home') { size(); go(h === 'walk' ? 0 : homeY); if (h === 'walk') pos = 0; } else if (h === 'walk' && prev) go(0); shown2(); lit(); read(); kick(); }
let lastHome = 0; addEventListener('scroll', () => { if (was === 'home') lastHome = scrollY; }, { passive: true });
document.addEventListener('click', e => { const a = e.target.closest('a[href="#walk"]'); if (a && was === 'home') { e.preventDefault(); go(0); } });
addEventListener('hashchange', route); size(); picks(); cards.forEach(card); route();
