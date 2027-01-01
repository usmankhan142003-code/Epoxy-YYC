#!/usr/bin/env node
// Usage: node studio/ultron/build.js <client>
// clients/<client>.json + films/<film>/ -> ../dist/<client>/site/ (upload this) and ../dist/<client>/preview.html (one file to open or send)
const fs = require('fs'), path = require('path'), at = (...p) => path.join(__dirname, ...p), die = m => { console.error(m); process.exit(1); };
const slug = process.argv[2]; if (!/^[a-z0-9-]+$/.test(slug || '') || !fs.existsSync(at('clients', slug + '.json'))) die('Usage: node studio/ultron/build.js <client>   (needs clients/<client>.json)');
const c = JSON.parse(fs.readFileSync(at('clients', slug + '.json'), 'utf8'));
for (const k of ['film', 'name', 'description', 'accent', 'cta', 'chapters', 'formTitle']) if (!c[k]?.length) die('Missing in client file: ' + k);
if (!/^#[0-9a-f]{6}$/i.test(c.accent)) die('accent must look like #ff6a3d');
if (!c.demo && !/^https:\/\//.test(c.formAction || '')) die('A live site needs formAction (an https form address). Otherwise keep "demo": true.');
const e = s => String(s ?? '').replace(/[&<>"']/g, m => `&#${m.charCodeAt(0)};`), each = (a, f) => (a || []).map(f).join(''), tel = (c.phone || '').replace(/[^\d+]/g, '');
const film = n => { const d = at('films', path.basename(n)); if (!fs.existsSync(d)) die('No film: ' + n); const f = fs.readdirSync(d).filter(x => x.endsWith('.webp')).sort(); return { n, d, f, labels: fs.existsSync(path.join(d, 'labels.json')) ? JSON.parse(fs.readFileSync(path.join(d, 'labels.json'))) : null }; };
const main = film(c.film), plan = c.planFilm && c.plan ? film(c.planFilm) : null;
const lum = [1, 3, 5].map(i => parseInt(c.accent.slice(i, i + 2), 16) / 255).map(v => v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4).reduce((s, v, i) => s + v * [.2126, .7152, .0722][i], 0);
const photo = (f, one) => { const p = at('clients', slug, path.basename(f)); if (!fs.existsSync(p)) die('Photo not found: ' + p); return one ? `data:image/${/png$/i.test(f) ? 'png' : /webp$/i.test(f) ? 'webp' : 'jpeg'};base64,` + fs.readFileSync(p, 'base64') : 'photos/' + encodeURIComponent(path.basename(f)); };
function html(one) {
  const src = m => m.f.map(x => one ? 'data:image/webp;base64,' + fs.readFileSync(path.join(m.d, x), 'base64') : `${m.n}/${x}`);
  const data = { main: src(main), plan: plan ? src(plan) : null, labels: plan?.labels, unit: c.plan?.unit };
  const poster = data.main[0];
  return `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>${e(c.name)}</title><meta name="claude:search" content="Property and builder website with a full-screen rendered film that plays as you scroll. ${e(c.description)}"><meta name="description" content="${e(c.description)}">${c.demo ? '<meta name="robots" content="noindex,nofollow">' : ''}
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Schibsted+Grotesk:wght@400;500;700&display=swap">
<style>:root{--a:${c.accent};--on:${lum > .19 ? '#14120f' : '#fff'}}
${fs.readFileSync(at('page.css'), 'utf8')}</style></head><body>
<header><b>${e(c.name)}</b><a class="btn" href="${tel ? 'tel:' + tel : '#contact'}">${tel ? e(c.phone) : e(c.cta)}</a></header>
<main><section class="film" id="film" style="--h:${main.f.length < 2 ? 130 : Math.max(500, c.chapters.length * 170)}vh"><div class="stick"><img class="poster" src="${poster}" alt="${e(c.description)}"><canvas aria-hidden="true"></canvas><div class="shade"></div>
${each(c.chapters, (h, i) => `<div class="ch" data-a="${+h.at[0]}" data-b="${+h.at[1]}">${i ? `<h2>${e(h.title)}</h2>` : `<h1>${e(h.title)}</h1>`}<p>${e(h.text)}</p>${h.cta ? `<a class="btn" href="#contact">${e(c.cta)}</a>` : ''}</div>`)}<div class="bar" aria-hidden="true"><i></i></div></div></section>
${c.facts ? `<section class="facts"><dl>${each(c.facts, f => `<div><dt>${e(f[1])}</dt><dd>${e(f[0])}</dd></div>`)}</dl></section>` : ''}
${plan ? `<section class="film plan" id="plan" style="--h:380vh"><div class="stick"><canvas aria-hidden="true"></canvas><div class="labels"></div><div class="intro"><h2>${e(c.plan.title)}</h2><p>${e(c.plan.text)}</p></div></div></section>
<section class="rooms"><ul>${each(c.plan.rooms, r => `<li><span>${e(r[0])}</span><b>${e(r[1])}</b></li>`)}</ul></section>` : ''}
${c.services ? `<section class="serv"><h2>What we do</h2><ul>${each(c.services, s => `<li><h3>${e(s[0])}</h3><p>${e(s[1])}</p></li>`)}</ul></section>` : ''}
${c.photos?.length ? `<section class="photos">${each(c.photos, p => `<img src="${photo(p[0], one)}" alt="${e(p[1])}" loading="lazy">`)}</section>` : ''}
${c.reviews?.length ? `<section class="serv"><h2>What clients say</h2><ul>${each(c.reviews, r => `<li><h3>${e(r[0])}</h3><p>${e(r[1])}</p></li>`)}</ul></section>` : ''}
${c.closing === false || plan ? '' : `<div class="last"><img src="${data.main.at(-1)}" alt="The finished house at dusk" loading="lazy"></div>`}
<section class="contact" id="contact"><div><h2>${e(c.formTitle)}</h2><p>${e(c.formText)}</p>${tel ? `<a class="tel" href="tel:${tel}">${e(c.phone)}</a>` : ''}${c.email ? `<a href="mailto:${e(c.email)}">${e(c.email)}</a>` : ''}</div>
<form ${c.demo ? 'data-demo' : `action="${e(c.formAction)}" method="post"`}><label>Name<input id="f-n" name="name" autocomplete="name" required></label><label>Phone<input id="f-p" name="phone" type="tel" autocomplete="tel" required></label><label>Message<textarea id="f-m" name="message" rows="3"></textarea></label><button class="btn">${e(c.cta)}</button><p role="status" class="msg"></p></form></section></main>
<footer>${e(c.note || c.name)}</footer>
<script>const DATA=${JSON.stringify(data).replace(/</g, '\\u003c')};
${fs.readFileSync(at('page.js'), 'utf8')}</script></body></html>`;
}
const out = at('../dist', slug), site = path.join(out, 'site'); fs.rmSync(out, { recursive: true, force: true }); fs.mkdirSync(site, { recursive: true });
for (const m of [main, plan]) if (m) { fs.mkdirSync(path.join(site, m.n), { recursive: true }); for (const x of m.f) fs.copyFileSync(path.join(m.d, x), path.join(site, m.n, x)); }
if (c.photos?.length) { fs.mkdirSync(path.join(site, 'photos'), { recursive: true }); for (const p of c.photos) fs.copyFileSync(at('clients', slug, path.basename(p[0])), path.join(site, 'photos', path.basename(p[0]))); }
fs.writeFileSync(path.join(site, 'index.html'), html(false)); fs.writeFileSync(path.join(out, 'preview.html'), html(true));
console.log(`studio/dist/${slug}/site/  and  studio/dist/${slug}/preview.html (${(fs.statSync(path.join(out, 'preview.html')).size / 1048576).toFixed(1)} MB)`);
