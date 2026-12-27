#!/usr/bin/env node
// Usage: node studio/shots.js <client>   Checks every preview and saves screenshots to studio/dist/<client>/shots/
// Needs Playwright (already installed in Claude Code cloud sessions).
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const slug = process.argv[2];
if (!/^[a-z0-9-]+$/.test(slug || '')) { console.error('Usage: node studio/shots.js <client>'); process.exit(1); }
const dir = path.join(__dirname, 'dist', slug), out = path.join(dir, 'shots');
(async () => {
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch(); let bad = 0;
  const jobs = fs.readdirSync(dir).filter(f => /^preview-.*\.html$/.test(f)).flatMap(f => [['desktop', 1360, 800], ['phone', 390, 844]].map(v => [f, ...v]));
  await Promise.all(jobs.map(async ([f, kind, width, height]) => {
    const p = await b.newPage({ viewport: { width, height }, deviceScaleFactor: 2 }), problems = [];
    p.on('pageerror', e => problems.push(e.message));
    await p.goto('file://' + path.join(dir, f));
    await p.evaluate(async () => {
      document.querySelectorAll('img').forEach(i => i.loading = 'eager');
      await Promise.all([document.fonts.ready, ...[...document.images].map(i => i.decode().catch(() => {}))]);
    });
    const r = await p.evaluate(() => ({ over: document.documentElement.scrollWidth - innerWidth, broken: [...document.images].filter(i => !i.naturalWidth).length }));
    if (r.over > 0) problems.push(`scrolls sideways by ${r.over}px`);
    if (r.broken) problems.push(`${r.broken} broken images`);
    const name = f.slice(8, -5) + '-' + kind;
    await p.screenshot({ path: path.join(out, name + '.png') });
    await p.screenshot({ path: path.join(out, name + '-full.png'), fullPage: true });
    if (problems.length) bad = 1;
    console.log(name + ': ' + (problems.join('; ') || 'ok'));
  }));
  await b.close(); process.exit(bad);
})();
