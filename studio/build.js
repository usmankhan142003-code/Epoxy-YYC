#!/usr/bin/env node
// Usage: node studio/build.js <client> [--look showroom|neighbour|ledger|all]
// Writes studio/dist/<client>/site/ (upload this folder) and preview-<look>.html (one file, images inside).
const fs = require('fs'), path = require('path');
const root = __dirname, args = process.argv.slice(2), slug = args[0];
const LOOKS = fs.readdirSync(path.join(root, 'looks')).filter(f => f.endsWith('.css') && f !== 'base.css').map(f => f.slice(0, -4));
const stop = m => { console.error(m); process.exit(1); };
if (!slug || !/^[a-z0-9-]+$/.test(slug)) stop('Usage: node studio/build.js <client> [--look ' + LOOKS.join('|') + '|all]');
const dir = path.join(root, 'clients', slug);
if (!fs.existsSync(path.join(dir, 'site.json'))) stop(`No studio/clients/${slug}/site.json`);
const c = JSON.parse(fs.readFileSync(path.join(dir, 'site.json'), 'utf8'));

const need = ['name', 'trade', 'city', 'phone', 'headline', 'intro', 'cta', 'colour', 'services'].filter(k => !c[k] || !c[k].length);
if (need.length) stop('site.json is missing: ' + need.join(', '));
if (!/^#[0-9a-f]{6}$/i.test(c.colour)) stop('colour must look like #2347e0');
const pictures = [c.hero, ...c.services, ...(c.gallery || [])].filter(x => x && x.image);
for (const f of [...pictures.map(x => x.image), c.beforeAfter?.before, c.beforeAfter?.after].filter(Boolean))
  if (path.basename(f) !== f || !fs.existsSync(path.join(dir, 'images', f))) stop(`Image not found: clients/${slug}/images/${f}`);
for (const x of pictures) if (!x.alt) console.warn('Add alt text for ' + x.image);
if (c.live && !c.formAction) stop('A live site needs formAction, or the quote form goes nowhere.');
if (c.live && !c.siteUrl) stop('A live site needs siteUrl.');
for (const [k, v] of [['formAction', c.formAction], ['siteUrl', c.siteUrl]]) if (v && !/^https:\/\//.test(v)) stop(k + ' must start with https://');

const lookArg = args.includes('--look') ? args[args.indexOf('--look') + 1] : c.look || LOOKS[0];
const looks = lookArg === 'all' ? LOOKS : [lookArg];
if (!looks.every(l => LOOKS.includes(l))) stop('Unknown look. Choose: ' + LOOKS.join(', '));

// Colour: any brand colour works, because text on it and text made from it are adjusted to stay readable.
const rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
const lum = h => { const [r, g, b] = rgb(h).map(v => (v /= 255) <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4); return .2126 * r + .7152 * g + .0722 * b; };
const contrast = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((m, n) => n - m); return (x + .05) / (y + .05); };
const shade = (h, k) => '#' + rgb(h).map(v => Math.round(v * k).toString(16).padStart(2, '0')).join('');
let accentText = c.colour; while (contrast(accentText, '#f1f1ef') < 4.6) accentText = shade(accentText, .94);
let deep = c.colour; while (lum(deep) > .035) deep = shade(deep, .92);
const onAccent = contrast('#ffffff', c.colour) >= 4.5 ? '#ffffff' : '#141414';

const e = s => String(s ?? '').replace(/[&<>"']/g, m => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[m]));
const tel = 'tel:' + c.phone.replace(/[^\d+]/g, '');
const each = (a, f) => (a || []).map(f).join('');
const FONTS = {
  showroom: 'family=Archivo:wdth,wght@100..125,400..800',
  neighbour: 'family=Gabarito:wght@600;800&family=Figtree:wght@400;600',
  ledger: 'family=Newsreader:opsz,wght@6..72,400..600&family=Instrument+Sans:wght@400;600'
};

function page(look, src) {
  const img = (x, cls = '', eager) => `<img ${cls && `class="${cls}"`} src="${src(x.image)}" alt="${e(x.alt)}" ${x.position ? `style="object-position:${e(x.position)}"` : ''} ${eager ? 'fetchpriority="high"' : 'loading="lazy"'}>`;
  const title = `${c.name} | ${c.trade} in ${c.city}`;
  const schema = { '@context': 'https://schema.org', '@type': c.schemaType || 'LocalBusiness', name: c.name, telephone: c.phone, email: c.email, address: c.address, url: c.siteUrl, areaServed: c.areas };
  const E = c.estimator, B = c.beforeAfter;
  const facts = [...(c.hours || []), ...(c.areas ? [['Serving', c.areas.join(', ')]] : []), ...(c.address ? [['Find us', c.address]] : [])];
  return `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${e(title)}</title>
<meta name="description" content="${e(c.intro)}">
${c.live ? `<link rel="canonical" href="${e(c.siteUrl)}">
<meta property="og:title" content="${e(title)}"><meta property="og:description" content="${e(c.intro)}">${c.hero ? `<meta property="og:image" content="${e(c.siteUrl.replace(/\/$/, ''))}/images/${e(c.hero.image)}">` : ''}
<script type="application/ld+json">${JSON.stringify(schema).replace(/</g, '\\u003c')}</script>` : '<meta name="robots" content="noindex, nofollow">'}
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?${FONTS[look] || FONTS.showroom}&display=swap">
<style>
:root{--accent:${c.colour};--on:${onAccent};--accent-text:${accentText};--deep:${deep}}
${fs.readFileSync(path.join(root, 'looks/base.css'), 'utf8')}
${fs.readFileSync(path.join(root, 'looks', look + '.css'), 'utf8')}
</style>
</head>
<body class="${look}${c.hero ? '' : ' nophoto'}">
${c.live ? '' : `<p class="concept">Design concept for ${e(c.name)}. Not the official website.</p>`}
<header class="top"><a class="logo" href="#top">${e(c.name)}</a>
<nav><a href="#services">Services</a>${c.gallery?.length ? '<a href="#work">Work</a>' : ''}${c.faq?.length ? '<a href="#questions">Questions</a>' : ''}</nav>
<a class="call" href="${tel}">${e(c.phone)}</a></header>
<main id="top">
<section class="hero">
<div class="copy"><h1>${e(c.headline)}</h1><p>${e(c.intro)}</p>
<div class="acts"><a class="btn" href="#quote">${e(c.cta)}</a><a class="link" href="${tel}">Call ${e(c.phone)}</a></div></div>
<div class="pic">${c.hero ? img(c.hero, '', 1) : `<dl class="card">${each(facts, ([k, v]) => `<div><dt>${e(k)}</dt><dd>${e(v)}</dd></div>`)}</dl>`}</div>
</section>
${c.proof ? `<ul class="proof">${each(c.proof, p => `<li><b>${e(p.big)}</b> ${e(p.small)}</li>`)}</ul>` : ''}
${E ? `<section class="est" id="estimate"><div><h2>${e(E.title)}</h2><p>${e(E.text)}</p>
<div class="chips">${each(E.presets, p => `<button type="button" data-size="${+p.size}" aria-pressed="${p.size === E.start}">${e(p.name)}</button>`)}</div></div>
<div class="calc"><label for="size">Size <output id="sizeOut" for="size">${(+E.start).toLocaleString('en-CA')} ${e(E.unit)}</output></label>
<input id="size" type="range" min="${+E.min}" max="${+E.max}" step="${+E.step || 10}" value="${+E.start}" data-low="${+E.low}" data-high="${+E.high}" data-unit="${e(E.unit)}">
<p class="price" id="price" aria-live="polite">$${(E.start * E.low).toLocaleString('en-CA')} to $${(E.start * E.high).toLocaleString('en-CA')}</p><small>${e(E.note)}</small></div></section>` : ''}
<section class="services" id="services"><h2>${e(c.servicesTitle || 'Services')}</h2>
<div class="list">${each(c.services, s => `<article>${s.image ? img(s) : ''}<div><h3>${e(s.name)}</h3><p>${e(s.text)}</p></div></article>`)}</div></section>
${B ? `<section class="ba"><div><h2>${e(B.title)}</h2><p>${e(B.text)}</p></div>
<div class="slide" style="--x:50%"><img src="${src(B.after)}" alt="After" loading="lazy"><img class="b" src="${src(B.before)}" alt="Before" loading="lazy"><i></i><input type="range" min="0" max="100" value="50" aria-label="Show before or after"></div></section>` : ''}
${c.process ? `<section class="process"><h2>${e(c.processTitle || 'How it works')}</h2><ol>${each(c.process, p => `<li><h3>${e(p.name)}</h3><p>${e(p.text)}</p></li>`)}</ol></section>` : ''}
${c.gallery?.length ? `<section class="work" id="work"><h2>${e(c.galleryTitle || 'Recent work')}</h2><div class="grid">${each(c.gallery, g => img(g))}</div></section>` : ''}
${c.reviews?.length ? `<section class="reviews"><h2>What customers say</h2><div>${each(c.reviews, r => `<figure><blockquote>${e(r.text)}</blockquote><figcaption>${e(r.name)}${r.source ? `, ${e(r.source)}` : ''}</figcaption></figure>`)}</div></section>` : ''}
${c.faq?.length ? `<section class="faq" id="questions"><h2>Common questions</h2><div>${each(c.faq, f => `<details><summary>${e(f.q)}</summary><p>${e(f.a)}</p></details>`)}</div></section>` : ''}
<section class="quote" id="quote"><div><h2>${e(c.formTitle || c.cta)}</h2><a class="big" href="${tel}">${e(c.phone)}</a>
${c.email ? `<p><a href="mailto:${e(c.email)}">${e(c.email)}</a></p>` : ''}<dl>${each(facts, ([k, v]) => `<div><dt>${e(k)}</dt><dd>${e(v)}</dd></div>`)}</dl></div>
<form ${c.live ? `action="${e(c.formAction)}" method="post"` : 'data-demo'}>
<label>Name<input name="name" id="f-name" autocomplete="name" required></label><label>Phone<input name="phone" id="f-phone" type="tel" autocomplete="tel" required></label>
<label class="w">Email<input name="email" id="f-email" type="email" autocomplete="email"></label>
<label class="w">What do you need?<select name="service" id="f-service">${each(c.services, s => `<option>${e(s.name)}</option>`)}<option>Something else</option></select></label>
<label class="w">Details<textarea name="message" id="f-message" rows="3"></textarea></label>
<button class="btn w">${e(c.cta)}</button><p class="w note" role="status"></p></form></section>
</main>
<footer><b>${e(c.name)}</b><span>${e(c.trade)} in ${e(c.city)}</span>${c.instagram ? `<a href="https://www.instagram.com/${encodeURIComponent(c.instagram)}/">Instagram</a>` : ''}</footer>
<div class="bar"><a href="${tel}">Call</a><a href="#quote">${e(c.cta)}</a></div>
<script>
{const $=s=>document.querySelector(s),size=$('#size'),n=v=>v.toLocaleString('en-CA');
if(size){const chips=[...document.querySelectorAll('.chips button')],draw=()=>{const v=+size.value,d=size.dataset;$('#sizeOut').textContent=n(v)+' '+d.unit;$('#price').textContent='$'+n(v*d.low)+' to $'+n(v*d.high);chips.forEach(b=>b.setAttribute('aria-pressed',+b.dataset.size===v))};
size.oninput=draw;chips.forEach(b=>b.onclick=()=>{size.value=b.dataset.size;draw()})}
const s=$('.slide');if(s)s.querySelector('input').oninput=ev=>s.style.setProperty('--x',ev.target.value+'%');
const f=$('form[data-demo]');if(f)f.onsubmit=ev=>{ev.preventDefault();f.querySelector('.note').textContent='This is a design preview, so nothing was sent. On the live site this reaches your inbox.'}}
</script>
</body></html>
`.replace(/^\s*\n/gm, '');
}

const mime = { '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png', '.webp': 'image/webp', '.avif': 'image/avif' };
const inline = f => { const t = mime[path.extname(f).toLowerCase()] || stop('Unsupported image type: ' + f); return `data:${t};base64,` + fs.readFileSync(path.join(dir, 'images', f)).toString('base64'); };
const out = path.join(root, 'dist', slug), site = path.join(out, 'site');
fs.rmSync(out, { recursive: true, force: true }); fs.mkdirSync(site, { recursive: true });
if (fs.existsSync(path.join(dir, 'images'))) fs.cpSync(path.join(dir, 'images'), path.join(site, 'images'), { recursive: true });
fs.writeFileSync(path.join(site, 'index.html'), page(looks.includes(c.look) ? c.look : looks[0], f => 'images/' + encodeURIComponent(f)));
for (const l of looks) { fs.writeFileSync(path.join(out, `preview-${l}.html`), page(l, inline)); console.log(`studio/dist/${slug}/preview-${l}.html`); }
console.log(`studio/dist/${slug}/site/  (upload this folder)`);
