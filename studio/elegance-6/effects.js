// Scroll effects for this site, adapted from React Bits (ScrollReveal, ScrollVelocity, ScrollStack, Magnet)
// so they run without React. React Bits: Copyright (c) 2026 David Haz, MIT + Commons Clause.
// Allowed as part of a website, including paid client work; not to be sold or shared on their own.
const FX = (() => {
  const still = matchMedia('(prefers-reduced-motion:reduce)').matches, clamp01 = v => Math.min(1, Math.max(0, v));

  // words sharpen one after another as the text scrolls up the screen
  function reveal(el, { base = .12, blur = 5, gap = .05, span = .5 } = {}) {
    if (still) return; const text = el.textContent; el.setAttribute('aria-label', text);
    el.innerHTML = `<span aria-hidden="true">${text.split(/(\s+)/).map(w => w.trim() ? `<span class="wd">${w}</span>` : w).join('')}</span>`;
    const w = [...el.querySelectorAll('.wd')], total = span + (w.length - 1) * gap, last = [];
    const paint = p => w.forEach((e, i) => { const t = clamp01((p * total - i * gap) / span); if (t === last[i]) return; last[i] = t; e.style.opacity = t >= 1 ? '' : base + (1 - base) * t; e.style.filter = t < 1 && blur ? `blur(${(blur * (1 - t)).toFixed(2)}px)` : ''; });
    paint(0); ScrollTrigger.create({ trigger: el, start: 'top 82%', end: 'bottom 48%', onUpdate: s => paint(s.progress), onRefresh: s => paint(s.progress) });
  }

  // an endless line of words that speeds up and changes direction with the scroll
  function velocity(el, speed, lenis) {
    const one = el.innerHTML; el.innerHTML = Array(4).fill(`<span class="set">${one}</span>`).join(''); if (still) return;
    let x = 0, dir = 1, f = 0, on = false; const set = el.firstElementChild;
    ScrollTrigger.create({ trigger: el, start: 'top bottom', end: 'bottom top', onToggle: s => { on = s.isActive; } });
    gsap.ticker.add((t, dt) => { if (!on) return; dt = Math.min(dt, 64); const v = lenis ? lenis.velocity : 0; f += (v / 9 - f) * (1 - Math.exp(-dt / 110)); if (Math.abs(f) > .15) dir = Math.sign(f);
      x -= dir * speed * (1 + Math.min(5, Math.abs(f))) * dt / 1000; const w = set.offsetWidth; if (w) x = ((x % w) - w) % w; el.style.transform = `translate3d(${x}px,0,0) skewX(${(-6 * Math.tanh(f / 4)).toFixed(2)}deg)`; });
  }

  // cards pile up; the ones underneath shrink back and darken
  function stack(cards, { step = .045, dim = .3 } = {}) {
    if (still) return; const inner = cards.map(c => c.firstElementChild);
    const run = () => { const top = cards.map(c => c.getBoundingClientRect().top), h = cards.map(c => c.offsetHeight); inner.forEach((e, i) => { let d = 0; for (let j = i + 1; j < cards.length; j++) d += clamp01((top[j - 1] + h[j - 1] - top[j]) / (h[j - 1] * .95)); e.style.transform = d ? `scale(${(1 - d * step).toFixed(4)})` : ''; e.style.setProperty('--dim', (1 - Math.pow(1 - dim, d)).toFixed(3)); }); };
    ScrollTrigger.create({ trigger: cards[0].parentElement, start: 'top bottom', end: 'bottom top', onUpdate: run, onRefresh: run });
  }

  // buttons lean toward the mouse
  function magnet(el, pull = .28) {
    if (still || !matchMedia('(hover:hover)').matches) return; const x = gsap.quickTo(el, 'x', { duration: .5, ease: 'power3' }), y = gsap.quickTo(el, 'y', { duration: .5, ease: 'power3' });
    el.addEventListener('pointermove', e => { const r = el.getBoundingClientRect(); x((e.clientX - r.left - r.width / 2) * pull); y((e.clientY - r.top - r.height / 2) * pull); }); el.addEventListener('pointerleave', () => { x(0); y(0); });
  }
  return { reveal, velocity, stack, magnet, still };
})();
