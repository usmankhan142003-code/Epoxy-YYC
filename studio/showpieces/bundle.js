#!/usr/bin/env node
// Usage: node studio/showpieces/bundle.js epoxy-pour   Writes studio/dist/epoxy-pour.html, one file with images inside.
const fs = require('fs'), path = require('path'), slug = process.argv[2];
if (!/^[a-z0-9-]+$/.test(slug || '')) { console.error('Usage: node studio/showpieces/bundle.js <name>'); process.exit(1); }
const dir = path.join(__dirname, slug), data = f => 'data:image/jpeg;base64,' + fs.readFileSync(path.join(dir, 'images', f + '.jpg')).toString('base64');
let html = fs.readFileSync(path.join(dir, 'index.html'), 'utf8');
const names = fs.readdirSync(path.join(dir, 'images')).filter(f => f.endsWith('.jpg')).map(f => f.slice(0, -4));
html = html.replace(/url\(images\/([\w-]+)\.jpg\)/g, (_, f) => `url(${data(f)})`).replace('<script>\n', () => `<script>window.IMG=${JSON.stringify(Object.fromEntries(names.map(f => [f, data(f)])))}</script>\n<script>\n`);
fs.mkdirSync(path.join(__dirname, '../dist'), { recursive: true });
fs.writeFileSync(path.join(__dirname, '../dist', slug + '.html'), html); console.log(`studio/dist/${slug}.html`);
