#!/usr/bin/env node
// Usage: node build.js <client>   Reads clients/<client>.json, writes ../../dist/house-<client>.html (one file, ready to send or host).
const fs = require('fs'), path = require('path'), slug = process.argv[2] || 'demo', here = f => path.join(__dirname, f);
const die = m => { console.error(m); process.exit(1); };
if (!/^[a-z0-9-]+$/.test(slug) || !fs.existsSync(here(`clients/${slug}.json`))) die(`No clients/${slug}.json`);
const c = JSON.parse(fs.readFileSync(here(`clients/${slug}.json`), 'utf8'));
for (const k of ['name', 'city', 'phone', 'accent', 'siding', 'services', 'steps']) if (!c[k]) die('Missing: ' + k);
if (!/^#[0-9a-f]{6}$/i.test(c.accent)) die('accent must look like #ff5a1f');
if (!c.demo && !/^https:\/\//.test(c.formAction || '')) die('A real client needs formAction (an https form address), or set "demo": true.');
const e = s => String(s ?? '').replace(/[&<>"']/g, m => `&#${m.charCodeAt(0)};`), each = (a, f) => (a || []).map(f).join('');
const lum = [1, 3, 5].map(i => parseInt(c.accent.slice(i, i + 2), 16) / 255).map(v => v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4).reduce((s, v, i) => s + v * [.2126, .7152, .0722][i], 0);
const photo = f => { const p = here('clients/' + path.basename(f)); if (!fs.existsSync(p)) die('Photo not found: ' + p); return `data:image/${/png$/i.test(f) ? 'png' : /webp$/i.test(f) ? 'webp' : 'jpeg'};base64,` + fs.readFileSync(p).toString('base64'); };
const js = require('esbuild').buildSync({ entryPoints: [here('main.js')], bundle: true, minify: true, write: false, format: 'iife', target: 'es2020' }).outputFiles[0].text;
const v = {
  NAME: e(c.name), CITY: e(c.city), PHONE: e(c.phone), TEL: c.phone.replace(/[^\d+]/g, ''), ACCENT: c.accent, ON: lum > .19 ? '#111' : '#fff', SIDING: e(c.siding),
  ROBOTS: c.demo ? '<meta name="robots" content="noindex,nofollow">' : '', NOTE: c.demo ? '<p class="demo">Demo site for a made-up builder.</p>' : '',
  FORM: c.demo ? 'data-demo' : `action="${e(c.formAction)}" method="post"`, EMAIL: c.email ? `<a href="mailto:${e(c.email)}">${e(c.email)}</a>` : '',
  SERVICES: each(c.services, s => `<li><h3>${e(s[0])}</h3><p>${e(s[1])}</p></li>`), STEPS: each(c.steps, s => `<li><h3>${e(s[0])}</h3><p>${e(s[1])}</p></li>`),
  PHOTOS: c.photos?.length ? `<section class="photos">${each(c.photos, p => `<img src="${photo(p[0])}" alt="${e(p[1])}" loading="lazy">`)}</section>` : '',
  JS: js.replace(/<\/script/gi, '<\\/script')
};
const html = fs.readFileSync(here('page.html'), 'utf8').replace(/%%(\w+)%%/g, (m, k) => { if (!(k in v)) die('Unknown slot ' + k); return v[k]; });
const out = here('../../dist'); fs.mkdirSync(out, { recursive: true }); fs.writeFileSync(path.join(out, `house-${slug}.html`), html);
console.log(`studio/dist/house-${slug}.html ${(html.length / 1024) | 0} KB`);
