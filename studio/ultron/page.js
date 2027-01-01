{
  const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ss = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
  const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
  function player(el, list, onDraw) {
    const cv = el.querySelector('canvas'), g = cv.getContext('2d'), img = Array(list.length), stick = el.querySelector('.stick'); let pos = 0, drawn = -1, started = false, dirty = true;
    // coarse frames first, so scrolling works early and gets smoother as the rest arrive
    const order = []; for (const step of [16, 8, 4, 2, 1]) for (let i = 0; i < list.length; i += step) if (!order.includes(i)) order.push(i); if (!order.includes(list.length - 1)) order.unshift(list.length - 1);
    // melt the plan picture's edges into the page colour
    const paper = [220, 219, 216], feather = (x, y, w, h) => { const q = Math.min(w, h) * .07; for (const [a, b, c, d, X, Y, W, H] of [[x, y, x, y + q, x, y - 1, w, q + 1], [x, y + h, x, y + h - q, x, y + h - q, w, q + 1], [x, y, x + q, y, x - 1, y, q + 1, h], [x + w, y, x + w - q, y, x + w - q, y, q + 1, h]]) { const f = g.createLinearGradient(a, b, c, d); f.addColorStop(0, `rgb(${paper})`); f.addColorStop(1, `rgba(${paper},0)`); g.fillStyle = f; g.fillRect(X, Y, W, H); } };
    let next = 0; const load = () => { if (next >= order.length) return; const i = order[next++], m = new Image(); m.decoding = 'async'; m.onload = () => { m.decode().catch(() => {}).then(() => { img[i] = m; dirty = true; load(); }); }; m.onerror = load; m.src = list[i]; };
    new IntersectionObserver((s, o) => { if (s.some(x => x.isIntersecting) && !started) { started = true; o.disconnect(); for (let k = 0; k < 6; k++) load(); } }, { rootMargin: '250% 0%' }).observe(el);
    const fit = () => { const q = Math.min(devicePixelRatio || 1, 2); cv.width = stick.clientWidth * q; cv.height = stick.clientHeight * q; dirty = true; }; addEventListener('resize', fit); fit();
    return () => {
      const r = el.getBoundingClientRect(); if (r.bottom < -50 || r.top > innerHeight + 50) return;
      const goal = clamp(-r.top / (r.height - innerHeight)); pos += (goal - pos) * (window.SNAP || calm ? 1 : .14); if (Math.abs(goal - pos) < .0004) pos = goal;
      const want = Math.round(pos * (list.length - 1)); let best = -1; for (let d = 0; d < list.length && best < 0; d++) best = img[want - d] ? want - d : img[want + d] ? want + d : -1;
      const m = img[best]; let box = null;
      if (m) { const plan = el.classList.contains('plan'), W = cv.width, H = cv.height, a = m.width / m.height, tall = H > W; let w, h, x, y;
        if (plan) { w = tall ? W * 1.5 : Math.min(W * .94, H * a * 1.05); h = w / a; x = tall ? (W - w) / 2 - w * .02 : W - w * .9; y = tall ? H * .56 - h / 2 : (H - h) / 2 + H * .02; } else { w = tall ? Math.max(W * 1.5, H * .5 * a) : Math.max(W, H * a); h = w / a; x = (W - w) / 2; y = tall ? H * .13 : (H - h) / 2; }
        box = { x: x / W, y: y / H, w: w / W, h: h / H }; if (best !== drawn || dirty) { if (plan) { g.clearRect(0, 0, W, H); } g.imageSmoothingQuality = 'high'; if (!plan && tall) { g.fillStyle = '#10151d'; g.fillRect(0, 0, W, H); g.drawImage(m, m.width * .3, 0, m.width * .4, 3, 0, 0, W, y + 2); } g.drawImage(m, x, y, w, h); if (!plan && tall) { const f = g.createLinearGradient(0, y + h * .72, 0, y + h); f.addColorStop(0, '#10151d00'); f.addColorStop(1, '#10151d'); g.fillStyle = f; g.fillRect(0, y + h * .72, W, h * .28 + 2); } if (plan) feather(x, y, w, h); drawn = best; dirty = false; } }
      onDraw(pos, best, box);
    };
  }
  const bar = document.querySelector('.bar i'), run = [], film = document.querySelector('#film'), chs = [...film.querySelectorAll('.ch')];
  run.push(player(film, DATA.main, p => { bar.style.transform = `scaleX(${p})`; for (const c of chs) { const a = +c.dataset.a, b = +c.dataset.b, o = (a <= 0 ? 1 : ss(a, a + .035, p)) * (1 - ss(b - .03, b, p)); c.style.opacity = o; c.style.visibility = o > .02 ? 'visible' : 'hidden'; if (!calm) c.style.transform = `translateY(${(1 - o) * 26}px)`; } }));
  const plan = document.querySelector('#plan');
  if (plan) {
    const L = plan.querySelector('.labels'), n = Object.keys(DATA.labels).length, names = Object.keys(DATA.labels[0]).filter(k => k.startsWith(DATA.unit)), tags = names.map(k => { const s = document.createElement('span'); s.textContent = k.slice(DATA.unit.length + 1); L.append(s); return s; });
    run.push(player(plan, DATA.plan, (p, i, b) => { L.classList.toggle('on', p > .86); if (!b || p < .7) return; const f = DATA.labels[Math.round(i / (DATA.plan.length - 1) * (n - 1))]; names.forEach((k, j) => { const x = b.x + f[k][0] * b.w, y = b.y + f[k][1] * b.h; tags[j].style.left = x * 100 + '%'; tags[j].style.top = y * 100 + '%'; tags[j].hidden = x < .06 || x > .94; }); }));
  }
  const tick = () => { for (const f of run) f(); requestAnimationFrame(tick); }; tick();
  const d = document.querySelector('form[data-demo]'); if (d) d.onsubmit = e => { e.preventDefault(); d.querySelector('.msg').textContent = 'This is a preview, so nothing was sent.'; };
}
