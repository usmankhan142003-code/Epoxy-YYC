'use strict';
// Page animation: GSAP for timing, SplitText for headlines, ScrollTrigger for scroll-driven sections.
gsap.registerPlugin(ScrollTrigger, SplitText); $$('#rooms article').forEach((a, i) => a.style.setProperty('--i', i));
document.fonts.ready.then(() => {
  if (calm) { caps.forEach(c => { c.show = on => { c.e.style.visibility = on ? 'visible' : 'hidden'; }; c.show(!!c.on); }); $('.frame').style.clipPath = 'none'; $$('.w').forEach(w => w.remove()); opened = 1; $('.frame').style.setProperty('--o', 1); $('#home').style.height = 'auto'; lit(); return; }
  // headlines over the film: each line slides up out of a mask, and leaves the way the walk is going
  caps.forEach(c => { let L = []; const p = c.e.querySelector('p');
    c.show = (on, back) => { if (on) gsap.set(c.e, { visibility: 'visible' }); gsap.killTweensOf(L); if (on) gsap.fromTo(L, { yPercent: back === false ? -112 : 112 }, { yPercent: 0, duration: 1.05, stagger: .09, ease: 'expo.out' }); else gsap.to(L, { yPercent: back ? 112 : -112, duration: .5, stagger: .04, ease: 'power3.in', onComplete: () => gsap.set(c.e, { visibility: 'hidden' }) }); if (p) gsap.to(p, { opacity: on ? 1 : 0, duration: on ? .9 : .3, delay: on ? .45 : 0, overwrite: true }); };
    if (p) gsap.set(p, { opacity: 0 }); SplitText.create(c.e.querySelector('h1,h2'), { type: 'lines', mask: 'lines', linesClass: 'ln', autoSplit: true, onSplit: s => { L = s.lines; if (c.seen) gsap.set(L, { yPercent: c.on ? 0 : 112 }); else { c.seen = 1; gsap.set(L, { yPercent: 112 }); if (c.on) c.show(true, true); } } }); });
  gsap.from('header', { yPercent: -100, duration: 1.1, ease: 'expo.out', delay: .15, clearProps: 'transform' }); if (scrollY < 10) gsap.from('#film', { scale: 1.12, duration: 2.2, ease: 'expo.out', clearProps: 'transform' });
  // room names
  let nm; nameIn = t => { nm?.revert(); $('#rname').textContent = t; nm = SplitText.create('#rname', { type: 'chars', mask: 'chars', charsClass: 'ln' }); gsap.from(nm.chars, { yPercent: 110, duration: .8, stagger: .022, ease: 'expo.out' }); }; if (open) nameIn(open.name);
  FX.reveal($('.reveal')); FX.velocity($('.run'), phone ? 60 : 110, lenis); FX.stack($$('#rooms article'));
  // the framed picture opens up to the whole screen
  const mm = gsap.matchMedia(), over = SplitText.create('.over h2', { type: 'words', mask: 'words', wordsClass: 'ln' }), st = f => ({ trigger: '#home', start: 'top top', end: 'bottom bottom', scrub: true, invalidateOnRefresh: true, onUpdate: s => { opened = clamp(s.progress / f); lit(); } });
  const words = tl => tl.set('.over', { visibility: 'visible' }, .56).from(over.words, { yPercent: 110, duration: .16, stagger: .012, ease: 'power3.out' }, .57).from('#looks', { opacity: 0, y: 20, duration: .1 }, .66).to({}, { duration: .14 });
  mm.add('(min-width:761px) and (min-aspect-ratio:1/1)', () => { words(gsap.timeline({ scrollTrigger: st(.6), defaults: { ease: 'none' } }).fromTo('.frame', { clipPath: 'inset(24% 34% 24% 34% round 6px)' }, { clipPath: 'inset(0% 0% 0% 0% round 0px)', duration: .58, ease: 'power2.inOut' }, 0).fromTo('.frame canvas', { scale: 1.22 }, { scale: 1, duration: .58, ease: 'power2.inOut' }, 0).to('.w.l', { xPercent: -130, duration: .5, ease: 'power2.in' }, 0).to('.w.r', { xPercent: 130, duration: .5, ease: 'power2.in' }, 0).to('.frame', { '--o': 1, duration: .16 }, .5)); });
  mm.add('(max-width:760px),(max-aspect-ratio:1/1)', () => { words(gsap.timeline({ scrollTrigger: st(.6), defaults: { ease: 'none' } }).fromTo('.frame', { clipPath: 'inset(8% 14% 8% 14% round 6px)' }, { clipPath: 'inset(0% 0% 0% 0% round 0px)', duration: .5, ease: 'power2.inOut' }, 0).fromTo('.frame canvas', { scale: 1.2 }, { scale: 1, duration: .5 }, 0).to('.w.l', { yPercent: -60, opacity: 0, duration: .34 }, .18).to('.w.r', { yPercent: 60, opacity: 0, duration: .34 }, .18)); });
  // the end: headline, then the name rises over the street
  const askL = SplitText.create('.ask h2', { type: 'lines', mask: 'lines', linesClass: 'ln' }); gsap.from(askL.lines, { yPercent: 112, duration: 1.1, stagger: .1, ease: 'expo.out', scrollTrigger: { trigger: '.ask', start: 'top 80%' } });
  gsap.from('.mark', { yPercent: 45, scale: .86, ease: 'none', scrollTrigger: { trigger: '.mark', start: 'top bottom', end: 'bottom 98%', scrub: true } });
  // other pages
  const heads = { gallery: SplitText.create('#v-gallery h1', { type: 'words', mask: 'words', wordsClass: 'ln' }), contact: SplitText.create('#v-contact h1', { type: 'words', mask: 'words', wordsClass: 'ln' }) }; let from = '';
  shown2 = () => { if (was !== from && heads[was]) gsap.fromTo(heads[was].words, { yPercent: 110 }, { yPercent: 0, duration: 1, stagger: .05, ease: 'expo.out' }); if (was === 'gallery') gsap.fromTo('#grid button', { opacity: 0, y: was === from ? 0 : 50 }, { opacity: 1, y: 0, duration: .9, stagger: .06, ease: 'power3.out' }); from = was; };
  shown2(); $$('.pill,.btn').forEach(b => FX.magnet(b)); ScrollTrigger.refresh(); kick();
});
let lastW = innerWidth; addEventListener('resize', () => { if (innerWidth !== lastW) { lastW = innerWidth; ScrollTrigger.refresh(); } }); ScrollTrigger.config({ ignoreMobileResize: true });
