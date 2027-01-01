'use strict';
const $ = (s, e = document) => e.querySelector(s), $$ = (s, e = document) => [...e.querySelectorAll(s)], clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ease = t => t * t * (3 - 2 * t), mix = (a, b, t) => a + (b - a) * t;
const phone = Math.min(screen.width, screen.height) < 700, SET = phone ? 'p' : 'd', calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
const metal = ['linear-gradient(115deg,#8f8a82,#dedad3 45%,#8b867e)', 'linear-gradient(115deg,#141414,#4a4a4a 45%,#151515)', 'linear-gradient(115deg,#5e4928,#b59a68 45%,#5f4a2a)', 'linear-gradient(115deg,#a07f45,#f1d9a4 45%,#a17f46)'];
const KP = ['cab', 'stone', 'metal'], swatch = (k, o) => k === 'metal' ? metal[o] : `url(sw/${k}${o}.webp)`;
let pick = { cab: 0, stone: 0, metal: 0 }; try { const s = JSON.parse(localStorage.getItem('elegance-picks')); for (const k of KP) if (PARTS[k][1][s?.[k]]) pick[k] = s[k]; } catch {}
const files = {}, image = src => files[src] ??= new Promise((ok, no) => { const i = new Image(); i.onload = () => (i.decode ? i.decode().catch(() => {}) : Promise.resolve()).then(() => ok(i)); i.onerror = () => { delete files[src]; no(Error(src)); }; i.src = src; });
let W = 0, H = 0, tall = false, page = 'home', raf = 0;

/* ---------- scroll reveals: everything follows the scroll position, never a timer ---------- */
let things = [];
function measure() { W = document.documentElement.clientWidth; H = $('#film .stage').clientHeight || innerHeight; tall = innerWidth / innerHeight < 1.15;
  things = $$(`#v-${page} [data-r], #v-${page} .words, #v-${page} .row article, #v-${page} #sum dl div`).map(e => { const t = e.style.transform; e.style.transform = 'none'; const r = e.getBoundingClientRect(); e.style.transform = t; return { e, y: r.top + scrollY, h: r.height, words: e.classList.contains('words') ? $$('span', e) : null, x: e.matches('article') ? [...e.parentNode.children].indexOf(e) : 0 }; }); reveal(); }
function reveal() { const max = document.documentElement.scrollHeight - innerHeight, vh = innerHeight;
  for (const t of things) {
    if (t.words) { const n = t.words.length, p = clamp((scrollY + vh * .82 - t.y) / (t.h + vh * .34)) * (n + 5); t.words.forEach((w, i) => { w.style.opacity = calm ? 1 : mix(.16, 1, clamp((p - i) / 5)); }); continue; }
    const a = Math.min(t.y - vh * .97, max - vh * .22), b = a + vh * .22, late = Math.min(t.x, 2) * vh * .05; let p = calm || t.y < vh * .9 ? 1 : ease(clamp((scrollY - a - late) / (b - a))); if (p !== t.p) { t.p = p; t.e.style.opacity = p; t.e.style.transform = p === 1 ? '' : `translateY(${(1 - p) * 46}px)`; }
  } }
$$('.words').forEach(e => { e.innerHTML = e.textContent.split(' ').map(w => `<span>${w}</span>`).join(' '); });

/* ---------- home: the street picture grows, then the film follows the scroll ---------- */
const sec = $('#film'), cv = $('#film canvas'), cx = cv.getContext('2d'), hero = $('.hero'), caps = $$('#film .cap').map(e => ({ e, a: +e.dataset.a, b: +e.dataset.b }));
const GROW = .9, PLAY = 3.9, STAY = .75, END = 313; let pos = 0, first = null, lastT = 0, D = 1, dirty = true, heroH = 300;
const film = new Film(SET, () => kick()); image('film/first.webp').then(i => { first = i; kick(); }, () => {});
function size() { measure(); if (page !== 'home') return; D = Math.min(devicePixelRatio || 1, phone ? 2.5 : 2, 2560 / W); const w = Math.round(W * D), h = Math.round(H * D); if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; } cx.imageSmoothingQuality = 'high'; sec.style.height = `${(1 + GROW + PLAY + STAY) * H}px`; hero.style.transform = 'none'; const b = $('.btns').getBoundingClientRect(), q = hero.getBoundingClientRect(); heroH = b.bottom - q.top; dirty = true; }
function box(g, f) { // where the picture sits: a rounded card at first, then the full screen (wide) or a tall frame that ends on the whole room (phones)
  if (tall) { const whole = W * 9 / 16, big = Math.min(W * 1.12, H * .58), end = ease(clamp((f - 268) / 42)), m = 16 * (1 - g); const h = mix(mix((W - 2 * m) * .74, big, g), whole, end), y = mix(mix(heroH + 34, H * .13 + 20, g), H * .24, end); return { x: m, y, w: W - 2 * m, h, r: 28 * (1 - g) }; }
  const cw = Math.min(W * .875, 1680), ch = cw * 9 / 16; return { x: mix((W - cw) / 2, 0, g), y: mix(heroH + Math.max(26, H * .045), 0, g), w: mix(cw, W, g), h: mix(Math.max(ch, H * .6), H, g), r: 28 * (1 - g) }; }
function drawFilm(now) {
  const dt = Math.min(50, now - lastT || 16); lastT = now; if (scrollY > sec.offsetHeight) return false;
  const s = scrollY / H, g = ease(clamp(s / GROW)), goal = clamp((s - GROW * .82) / PLAY) * END, d = goal - pos; pos = Math.abs(d) < .06 || calm ? goal : pos + d * (1 - Math.exp(-dt / (phone ? 90 : 50))); film.seek(pos);
  const im = film.get(pos) || first, b = box(g, pos); cx.setTransform(D, 0, 0, D, 0, 0); cx.clearRect(0, 0, W, H);
  if (im) { const iw = im.videoWidth || im.width, ih = im.videoHeight || im.height, k = Math.max(b.w / iw, b.h / ih), w = iw * k, h = ih * k; cx.save(); cx.beginPath(); if (cx.roundRect) cx.roundRect(b.x, b.y, b.w, b.h, b.r); else cx.rect(b.x, b.y, b.w, b.h); cx.clip(); cx.drawImage(im, b.x + (b.w - w) / 2, b.y + (b.h - h) / 2, w, h);
    if (!tall) { const q = cx.createLinearGradient(0, H * .5, 0, H); q.addColorStop(0, 'rgba(0,0,0,0)'); q.addColorStop(1, `rgba(0,0,0,${.5 * g})`); cx.fillStyle = q; cx.fillRect(0, H * .5, W, H * .5); } cx.restore(); }
  const o = clamp(1 - s / (GROW * .5)); hero.style.opacity = o; hero.style.visibility = o ? '' : 'hidden'; hero.style.transform = `translateY(${-s * H * .55}px)`; if (tall) sec.style.setProperty('--below', `${b.y + b.h + 30}px`);
  for (const c of caps) { const q = Math.min(clamp((pos - c.a) / (c.b > 900 ? 7 : 16)), clamp((c.b - pos) / 16)); if (q !== c.q) { c.q = q; c.e.style.opacity = ease(q); c.e.style.visibility = q ? 'visible' : 'hidden'; c.e.style.transform = `translateY(${(pos < (c.a + c.b) / 2 ? 1 : -1) * (1 - ease(q)) * 40}px)`; } }
  film.dirty = false; return Math.abs(goal - pos) > .001 || film.busy || film.dirty || (film.mode && !film.failed && film.shown !== Math.round(pos)); }

/* ---------- picture that grows to the edges ---------- */
const grow = $('.grow'), gi = $('img', grow); function growing() { const r = grow.getBoundingClientRect(), vh = innerHeight, p = calm ? 1 : ease(clamp((vh - r.top) / (Math.min(r.height, vh) * .95))), m = mix(W * .0625, 0, p); gi.style.clipPath = p === 1 ? 'none' : `inset(${m * .5}px ${m}px 0 round ${28 * (1 - p)}px)`; }

/* ---------- room cards ---------- */
const CARDS = [['k0', 'Kitchen', 'Cabinets, stone, taps and handles.'], ['l0', 'Living room', 'Fireplace, floor and window frames.'], ['t2', 'Front bedroom', 'A feature wall in any of four finishes.'], ['u0', 'Second bedroom', 'Walls and curtains.'], ['m1', 'Primary bedroom', 'Wall, floor and window frames.'], ['b3', 'Ensuite', 'Tile, cabinets and taps.']];
const row = $('#row'); row.innerHTML = CARDS.map(([f, n, t]) => `<article><img src="gallery/${f}.webp" alt="${n}" loading="lazy" width="1920" height="1080"><p>${n}. ${t}</p></article>`).join(''); $('#dots').innerHTML = CARDS.map(c => `<button aria-label="${c[1]}"></button>`).join('');
let card = 0; const step = () => row.children[1].offsetLeft - row.children[0].offsetLeft, slide = i => row.scrollTo({ left: clamp(i, 0, 5) * step(), behavior: calm ? 'auto' : 'smooth' });
function dots() { card = row.scrollLeft > row.scrollWidth - row.clientWidth - 4 ? 5 : clamp(Math.round(row.scrollLeft / step()), 0, 5); $$('#dots button').forEach((b, i) => i === card ? b.setAttribute('aria-current', 'true') : b.removeAttribute('aria-current')); $('#prev').disabled = card === 0; $('#next').disabled = card === 5; }
row.addEventListener('scroll', dots, { passive: true }); $('#dots').onclick = e => { const i = $$('#dots button').indexOf(e.target); if (i >= 0) slide(i); }; $('#prev').onclick = () => slide(card - 1); $('#next').onclick = () => slide(card + 1);

/* ---------- design page: the kitchen with your finishes ---------- */
const kc = $('#view canvas'), kx = kc.getContext('2d'), now = {}; let base = null, kraf = 0;
async function setK(k, o, instant) { const L = now[k] ??= []; L.want = o; let im = null; if (o) try { im = await image(`rooms/${SET}/k-${k}-${o}.webp`); } catch { toast('That finish didn’t load. Try it again.'); return; } if (L.want !== o || L.at(-1)?.o === o || (!L.length && !o)) return; L.push({ o, im, t: instant || calm ? -1e9 : performance.now() }); paintK(); }
function paintK() { if (!kraf) kraf = requestAnimationFrame(t => { kraf = 0; if (!base) return; let busy = false; kx.globalAlpha = 1; kx.drawImage(base, 0, 0, 1920, 1080);
  for (const k of ['stone', 'cab', 'metal']) { const L = now[k], b = BOX.k[k]; if (!L?.length) continue; const top = L.at(-1), a = ease(clamp((t - top.t) / 420)), old = L.length > 1 ? L.at(-2) : null; if (a < 1) busy = true; else if (L.length > 1) L.splice(0, L.length - 1); if (a < 1 && old?.im) { kx.globalAlpha = top.im ? 1 : 1 - a; kx.drawImage(old.im, b[0], b[1], b[2], b[3]); } if (top.im) { kx.globalAlpha = a; kx.drawImage(top.im, b[0], b[1], b[2], b[3]); } kx.globalAlpha = 1; } if (busy) paintK(); }); }
function choose(p) { pick = { ...pick, ...p }; try { let s = {}; try { s = JSON.parse(localStorage.getItem('elegance-picks')) || {}; } catch {} localStorage.setItem('elegance-picks', JSON.stringify({ ...s, ...pick })); } catch {} for (const k of KP) setK(k, pick[k]); marks(); }
const parts = $('#parts'); parts.innerHTML = KP.map(k => `<div class="part" data-k="${k}"><button aria-expanded="false"><i></i>${PARTS[k][0]}</button><div class="in"><div><div class="sws">${PARTS[k][1].map((n, o) => `<button data-o="${o}" aria-label="${n}" style="background-image:${swatch(k, o)}"></button>`).join('')}</div><p></p></div></div></div>`).join('');
function openPart(k) { $$('.part').forEach(p => { const on = p.dataset.k === k; p.classList.toggle('on', on); p.firstChild.setAttribute('aria-expanded', on); }); }
function marks() { for (const p of $$('.part')) { const k = p.dataset.k; $$('.sws button', p).forEach((b, o) => b.setAttribute('aria-pressed', o === pick[k])); $('p', p).textContent = PARTS[k][1][pick[k]]; } $$('#sum dd').forEach((d, i) => { d.textContent = PARTS[KP[i]][1][pick[KP[i]]]; }); }
$('#sum dl').innerHTML = KP.map(k => `<div><dt>${PARTS[k][0]}</dt><dd></dd></div>`).join('');
parts.onclick = e => { const p = e.target.closest('.part'), b = e.target.closest('button'); if (!b) return; if (b.dataset.o) choose({ [p.dataset.k]: +b.dataset.o }); else openPart(p.classList.contains('on') ? null : p.dataset.k); };
let map; const surface = async e => { map ??= image('rooms/k-map.png').then(i => { const c = document.createElement('canvas'); c.width = 320; c.height = 180; const x = c.getContext('2d'); x.drawImage(i, 0, 0); return x.getImageData(0, 0, 320, 180).data; }); const d = await map, r = kc.getBoundingClientRect(), u = (e.clientX - r.x) / r.width * 320, v = (e.clientY - r.y) / r.height * 180; for (const [a, b] of [[0, 0], [3, 0], [-3, 0], [0, 3], [0, -3], [6, 0], [-6, 0], [0, 6], [0, -6]]) { const X = Math.round(u + a), Y = Math.round(v + b); if (X < 0 || Y < 0 || X > 319 || Y > 179) continue; const k = ORDER[Math.round(d[(Y * 320 + X) * 4] / 25) - 1]; if (KP.includes(k)) return k; } return null; };
kc.onclick = async e => { const k = await surface(e); if (k) { openPart(k); choose({ [k]: (pick[k] + 1) % PARTS[k][1].length }); } }; kc.onpointermove = async e => { if (e.pointerType === 'mouse') kc.style.cursor = await surface(e) ? 'pointer' : ''; };
async function kitchen() { if (base) return; try { base = await image(`rooms/${SET}/k.webp`); for (const k of KP) setK(k, pick[k], true); paintK(); for (const k of KP) for (const o of [1, 2, 3]) image(`rooms/${SET}/k-${k}-${o}.webp`).catch(() => {}); } catch { toast('The kitchen didn’t load. Refresh to try again.'); } }

/* ---------- four looks, wiped in by the scroll ---------- */
const looks = $('#looks'), pics = $('.pics'), names = $('.names'); pics.innerHTML = LOOKS.map((l, i) => `<div><img src="gallery/k${i}.webp" alt="The kitchen in the ${l[0]} look" loading="lazy" width="1920" height="1080"></div>`).join(''); names.innerHTML = LOOKS.map((l, i) => `<div><h2>${l[0]}</h2><p>${KP.map(k => PARTS[k][1][l[1][k]]).join(', ')}</p><button class="btn" data-l="${i}">Use this look</button></div>`).join('');
function wipe() { const r = looks.getBoundingClientRect(), p = clamp(-r.top / (r.height - innerHeight)) * 3.5; [...pics.children].forEach((e, i) => { const q = i ? ease(clamp((p - i + .62) / .62)) : 1; e.style.clipPath = q === 1 ? 'none' : `inset(${(1 - q) * 100}% 0 0 0)`; }); [...names.children].forEach((e, i) => { const a = i ? clamp((p - i + .22) / .2) : 1, b = i < 3 ? clamp((i + .58 - p) / .2) : 1, q = Math.min(a, b); e.style.opacity = q; e.style.visibility = q > .02 ? 'visible' : 'hidden'; e.style.transform = `translateY(${a < 1 ? (1 - a) * 50 : (b - 1) * 50}px)`; }); }
names.onclick = e => { const b = e.target.closest('button'); if (!b) return; const l = LOOKS[b.dataset.l][1]; choose({ cab: l.cab, stone: l.stone, metal: l.metal }); scrollTo({ top: 0, behavior: calm ? 'auto' : 'smooth' }); };

/* ---------- pages, menu ---------- */
let tt; function toast(t) { const e = $('#toast'); e.textContent = t; e.classList.add('on'); clearTimeout(tt); tt = setTimeout(() => e.classList.remove('on'), 2600); }
const head = $('#top'), menu = on => { head.classList.toggle('open', on); $('#menu').setAttribute('aria-expanded', on); document.documentElement.style.overflow = on ? 'hidden' : ''; }; $('#menu').onclick = () => menu(!head.classList.contains('open')); addEventListener('keydown', e => { if (e.key === 'Escape') menu(false); });
$('#nav').onclick = e => { const b = e.target.closest('[data-soon]'); if (b) toast(`${b.dataset.soon} comes next, once you like this style.`); else menu(false); };
document.addEventListener('click', e => { if (e.target.closest('a[href="#home"]') && page === 'home') scrollTo({ top: 0, behavior: calm ? 'auto' : 'smooth' }); });
function route(ev) { page = location.hash === '#design' ? 'design' : 'home'; for (const n of ['home', 'design']) $('#v-' + n).hidden = n !== page; $$('nav a').forEach(a => a.hash === '#' + page ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current')); menu(false); if (ev) { scrollTo(0, 0); pos = 0; if (!calm) $('#v-' + page).animate([{ opacity: 0 }, { opacity: 1 }], { duration: 450 }); } if (page === 'design') kitchen(); else dots(); size(); kick(); }
function kick() { if (!raf) raf = requestAnimationFrame(t => { raf = 0; reveal(); if (page === 'home') { growing(); if (drawFilm(t)) kick(); } else wipe(); }); }
addEventListener('scroll', kick, { passive: true }); addEventListener('hashchange', route); new ResizeObserver(() => { size(); kick(); }).observe(document.body); addEventListener('resize', () => { size(); kick(); });
openPart('cab'); marks(); route();
