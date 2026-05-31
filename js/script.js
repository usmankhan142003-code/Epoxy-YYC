/* ============================================================
   EPOXY YYC — Main Scripts v2
   ============================================================ */

/* ---- LOADER ---- */
const loader = document.getElementById('loader');

function dismissLoader() {
  loader.classList.add('shattering');
  setTimeout(() => loader.classList.add('done'), 480);
}

// Auto-dismiss after animation completes (~3s)
setTimeout(dismissLoader, 3000);

// Click anywhere to skip
loader.addEventListener('click', dismissLoader);


/* ---- CUSTOM CURSOR ---- */
const dot  = document.getElementById('cursorDot');
const ring = document.getElementById('cursorRing');

let mouseX = 0, mouseY = 0;
let ringX  = 0, ringY  = 0;

document.addEventListener('mousemove', (e) => {
  mouseX = e.clientX;
  mouseY = e.clientY;
  dot.style.left = mouseX + 'px';
  dot.style.top  = mouseY + 'px';
});

// Ring follows with lag
function animateRing() {
  ringX += (mouseX - ringX) * 0.12;
  ringY += (mouseY - ringY) * 0.12;
  ring.style.left = ringX + 'px';
  ring.style.top  = ringY + 'px';
  requestAnimationFrame(animateRing);
}
animateRing();

// Ring grows on interactive elements
const hoverEls = document.querySelectorAll('a, button, .portfolio__item, .filter-btn, .faq__q, .compare__handle');
hoverEls.forEach(el => {
  el.addEventListener('mouseenter', () => ring.classList.add('hover'));
  el.addEventListener('mouseleave', () => ring.classList.remove('hover'));
});


/* ---- NAV: scroll effect + mobile menu ---- */
const nav      = document.getElementById('nav');
const burger   = document.getElementById('burger');
const mobileMenu = document.getElementById('mobileMenu');
const mobileLinks = document.querySelectorAll('.mobile-link');

window.addEventListener('scroll', () => {
  nav.classList.toggle('scrolled', window.scrollY > 50);
});

burger.addEventListener('click', () => {
  burger.classList.toggle('open');
  mobileMenu.classList.toggle('open');
});

mobileLinks.forEach(link => {
  link.addEventListener('click', () => {
    burger.classList.remove('open');
    mobileMenu.classList.remove('open');
  });
});


/* ---- SCROLL REVEAL ---- */
const reveals = document.querySelectorAll('.reveal');
const revealObserver = new IntersectionObserver((entries) => {
  entries.forEach(entry => {
    if (entry.isIntersecting) {
      entry.target.classList.add('visible');
      revealObserver.unobserve(entry.target);
    }
  });
}, { threshold: 0.1 });

reveals.forEach(el => revealObserver.observe(el));


/* ---- COUNT-UP ANIMATION (trust bar) ---- */
function countUp(el, target, duration = 1800) {
  const suffix = el.querySelector('span') ? el.querySelector('span').outerHTML : '';
  const text   = el.textContent;
  let start = 0;
  const step  = timestamp => {
    if (!start) start = timestamp;
    const progress = Math.min((timestamp - start) / duration, 1);
    const eased = 1 - Math.pow(1 - progress, 3);
    const current = Math.floor(eased * target);
    el.innerHTML = current + suffix;
    if (progress < 1) requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
}

const trustNums = document.querySelectorAll('.trust__num[data-target]');
const countObserver = new IntersectionObserver(entries => {
  entries.forEach(entry => {
    if (entry.isIntersecting) {
      const el     = entry.target;
      const target = parseInt(el.dataset.target);
      countUp(el, target);
      countObserver.unobserve(el);
    }
  });
}, { threshold: 0.5 });

trustNums.forEach(el => countObserver.observe(el));


/* ---- BEFORE/AFTER COMPARISON SLIDER ---- */
window.addEventListener('load', () => {
  const slider = document.getElementById('compareSlider');
  const handle = document.getElementById('compareHandle');
  const before = slider ? slider.querySelector('.compare__before') : null;
  if (!slider || !handle || !before) return;

  let dragging = false;

  function setPos(clientX) {
    const rect = slider.getBoundingClientRect();
    let pct = (clientX - rect.left) / rect.width;
    pct = Math.max(0.02, Math.min(0.98, pct));
    before.style.clipPath = `inset(0 ${((1 - pct) * 100).toFixed(2)}% 0 0)`;
    handle.style.left     = (pct * 100).toFixed(2) + '%';
  }

  // Init centered
  const r = slider.getBoundingClientRect();
  setPos(r.left + r.width / 2);

  // Mouse
  handle.addEventListener('mousedown',  (e) => { e.preventDefault(); dragging = true; });
  document.addEventListener('mousemove', (e) => { if (dragging) setPos(e.clientX); });
  document.addEventListener('mouseup',   ()  => { dragging = false; });

  // Touch
  handle.addEventListener('touchstart',  (e) => { e.preventDefault(); dragging = true; }, { passive: false });
  document.addEventListener('touchmove',  (e) => { if (dragging) setPos(e.touches[0].clientX); }, { passive: true });
  document.addEventListener('touchend',   ()  => { dragging = false; });

  // Click anywhere on slider
  slider.addEventListener('click', (e) => { if (!handle.contains(e.target)) setPos(e.clientX); });
});


/* ---- PORTFOLIO FILTER ---- */
const filterBtns   = document.querySelectorAll('.filter-btn');
const portfolioItems = document.querySelectorAll('.portfolio__item');

filterBtns.forEach(btn => {
  btn.addEventListener('click', () => {
    filterBtns.forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    const filter = btn.dataset.filter;
    portfolioItems.forEach(item => {
      const show = filter === 'all' || item.dataset.category === filter;
      item.classList.toggle('hidden', !show);
    });
  });
});


/* ---- LIGHTBOX ---- */
const lightbox      = document.getElementById('lightbox');
const lightboxImg   = document.getElementById('lightboxImg');
const lightboxClose = document.getElementById('lightboxClose');

portfolioItems.forEach(item => {
  item.addEventListener('click', () => {
    const img = item.querySelector('img');
    lightboxImg.src = img.src;
    lightboxImg.alt = img.alt;
    lightbox.classList.add('open');
    document.body.style.overflow = 'hidden';
  });
});

lightboxClose.addEventListener('click', closeLightbox);
lightbox.addEventListener('click', (e) => { if (e.target === lightbox) closeLightbox(); });
document.addEventListener('keydown', (e) => { if (e.key === 'Escape') closeLightbox(); });

function closeLightbox() {
  lightbox.classList.remove('open');
  document.body.style.overflow = '';
}


/* ---- TESTIMONIALS CAROUSEL ---- */
const track    = document.getElementById('testimonialsTrack');
const dotsCont = document.getElementById('testimonialsDots');
const cards    = track ? Array.from(track.querySelectorAll('.testimonial-card')) : [];

let currentSlide = 0;
const getVisible = () => window.innerWidth < 768 ? 1 : 3;

function getTotalSlides() {
  return Math.ceil(cards.length / getVisible());
}

function buildDots() {
  dotsCont.innerHTML = '';
  for (let i = 0; i < getTotalSlides(); i++) {
    const btn = document.createElement('button');
    btn.setAttribute('aria-label', `Slide ${i + 1}`);
    if (i === currentSlide) btn.classList.add('active');
    btn.addEventListener('click', () => goToSlide(i));
    dotsCont.appendChild(btn);
  }
}

function goToSlide(index) {
  currentSlide = Math.max(0, Math.min(index, getTotalSlides() - 1));
  if (!cards.length) return;
  const cardW = cards[0].offsetWidth + 24;
  track.style.transform = `translateX(-${currentSlide * getVisible() * cardW}px)`;
  document.querySelectorAll('.testimonials__dots button').forEach((btn, i) => {
    btn.classList.toggle('active', i === currentSlide);
  });
}

if (track) {
  buildDots();
  window.addEventListener('resize', () => { buildDots(); goToSlide(0); });

  let auto = setInterval(() => goToSlide((currentSlide + 1) % getTotalSlides()), 4500);
  track.parentElement.addEventListener('mouseenter', () => clearInterval(auto));
  track.parentElement.addEventListener('mouseleave', () => {
    auto = setInterval(() => goToSlide((currentSlide + 1) % getTotalSlides()), 4500);
  });
}


/* ---- FAQ ACCORDION ---- */
document.querySelectorAll('.faq__item').forEach(item => {
  item.querySelector('.faq__q').addEventListener('click', () => {
    const isOpen = item.classList.contains('open');
    document.querySelectorAll('.faq__item').forEach(i => {
      i.classList.remove('open');
      i.querySelector('.faq__a').style.maxHeight = null;
    });
    if (!isOpen) {
      item.classList.add('open');
      item.querySelector('.faq__a').style.maxHeight = item.querySelector('.faq__a').scrollHeight + 'px';
    }
  });
});


/* ---- SMOOTH SCROLL ---- */
document.querySelectorAll('a[href^="#"]').forEach(a => {
  a.addEventListener('click', e => {
    const target = document.querySelector(a.getAttribute('href'));
    if (target) {
      e.preventDefault();
      target.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  });
});


/* ---- METALLIC ROOT SPREAD ---- */
(function () {
  const canvas = document.getElementById('lightning-canvas');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');

  const GROW_MS = 2200;
  const HOLD_MS = 1000;
  const FADE_MS = 2600;

  function resize() {
    canvas.width  = window.innerWidth;
    canvas.height = window.innerHeight;
  }
  resize();
  window.addEventListener('resize', resize);

  let allBranches = [];
  let animating   = false;
  let startTime   = null;
  let rafId       = null;

  /*
   * Grow one branch recursively.
   * angle: radians — 0=right, PI/2=down, PI=left, -PI/2=up
   * startF/endF: fraction of GROW_MS when this branch starts and finishes growing
   */
  function growBranch(x, y, angle, depth, startF, endF) {
    if (depth > 3) return null;

    const W = canvas.width;
    const H = canvas.height;
    const step     = 20 + Math.random() * 18;
    const numSteps = depth === 0
      ? Math.ceil((Math.max(W, H) * 1.3) / step)   // trunk spans whole screen
      : 6 + Math.floor(Math.random() * (14 - depth * 3));

    const pts      = [[x, y]];
    let cx = x, cy = y, a = angle;
    const spawnedChildren = [];

    // Per-depth angle drift — deeper = more wandering
    const drift    = [0.15, 0.35, 0.55, 0.7][depth] || 0.5;
    // Probability of spawning a child at each step
    const spawnP   = [0.28, 0.30, 0.24, 0][depth] || 0;
    // How wide the child branches spread from the parent angle
    const spreadLo = [0.5, 0.65, 0.5, 0.4][depth] || 0.4;
    const spreadHi = [1.1, 1.4, 1.2, 0.9][depth] || 0.8;

    for (let i = 0; i < numSteps; i++) {
      a += (Math.random() - 0.5) * drift;

      // Trunk: keep mostly downward
      if (depth === 0 && Math.sin(a) < 0.45) a += 0.18;

      cx += Math.cos(a) * step;
      cy += Math.sin(a) * step;
      // Soft clamp — let branches go slightly off-screen so they don't feel truncated
      cx  = Math.max(-30, Math.min(W + 30, cx));
      pts.push([cx, cy]);

      if (i > 1 && Math.random() < spawnP) {
        const side        = Math.random() < 0.5 ? 1 : -1;
        const childAngle  = a + side * (spreadLo + Math.random() * (spreadHi - spreadLo));
        const tAtSpawn    = startF + (i / numSteps) * (endF - startF);
        const childEnd    = Math.min(tAtSpawn + (endF - startF) * (0.5 + Math.random() * 0.5), 1);
        const child       = growBranch(cx, cy, childAngle, depth + 1, tAtSpawn, childEnd);
        if (child) spawnedChildren.push(child);
      }
    }

    const baseA = [0.9, 0.65, 0.42, 0.25][depth] || 0.2;
    const grad  = ctx.createLinearGradient(pts[0][0], pts[0][1], pts[pts.length - 1][0], pts[pts.length - 1][1]);
    grad.addColorStop(0,   `rgba(255, 225, 120, ${baseA})`);
    grad.addColorStop(0.4, `rgba(212, 160,  30, ${baseA * 0.75})`);
    grad.addColorStop(1,   `rgba(180, 130,  15, ${baseA * 0.15})`);
    return { pts, depth, startF, endF, baseA, grad, children: spawnedChildren };
  }

  function flatten(node, out = []) {
    if (!node) return out;
    out.push(node);
    node.children.forEach(c => flatten(c, out));
    return out;
  }

  function buildTree() {
    const W = canvas.width;
    // Two seed roots spread across the top so branches cover the full screen
    const seeds = [
      { x: W * 0.25 + Math.random() * W * 0.15, angle: Math.PI / 2 + (Math.random() - 0.5) * 0.5 },
      { x: W * 0.60 + Math.random() * W * 0.15, angle: Math.PI / 2 + (Math.random() - 0.5) * 0.5 },
    ];
    allBranches = [];
    seeds.forEach(({ x, angle }) => {
      const root = growBranch(x, -15, angle, 0, 0, 0.55);
      flatten(root, allBranches);
    });
  }

  function tracePath(pts, upTo) {
    const end = Math.max(2, Math.floor(pts.length * upTo));
    const vis = pts.slice(0, end);
    ctx.beginPath();
    ctx.moveTo(vis[0][0], vis[0][1]);
    for (let i = 1; i < vis.length - 1; i++) {
      const mx = (vis[i][0] + vis[i + 1][0]) / 2;
      const my = (vis[i][1] + vis[i + 1][1]) / 2;
      ctx.quadraticCurveTo(vis[i][0], vis[i][1], mx, my);
    }
    ctx.lineTo(vis[vis.length - 1][0], vis[vis.length - 1][1]);
  }

  function drawBranch(b, progress) {
    const { pts, depth, startF, endF, baseA, grad } = b;
    if (progress <= startF || pts.length < 2) return;

    const localP = Math.min((progress - startF) / Math.max(endF - startF, 0.01), 1);
    const lineW  = [2.4, 1.5, 0.9, 0.5][depth] || 0.5;

    tracePath(pts, localP);

    // Glow halo — wide semi-transparent stroke, no shadowBlur
    ctx.strokeStyle = `rgba(212, 160, 30, ${baseA * 0.18})`;
    ctx.lineWidth   = lineW + 5;
    ctx.stroke();

    // Main metallic line
    ctx.strokeStyle = grad;
    ctx.lineWidth   = lineW;
    ctx.stroke();
  }

  function drawFrame(ts) {
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    if (!startTime) startTime = ts;
    const elapsed = ts - startTime;

    const growP = Math.min(elapsed / GROW_MS, 1);
    const fadeP = elapsed > GROW_MS + HOLD_MS
      ? Math.min((elapsed - GROW_MS - HOLD_MS) / FADE_MS, 1) : 0;
    const alpha = 1 - (fadeP * fadeP * (3 - 2 * fadeP));

    if (alpha <= 0) {
      animating   = false;
      allBranches = [];
      startTime   = null;
      rafId       = null;
      return;
    }

    ctx.globalAlpha = alpha * 0.68;
    allBranches.forEach(b => drawBranch(b, growP));
    ctx.globalAlpha = 1;

    rafId = requestAnimationFrame(drawFrame);
  }

  function pour() {
    if (animating) return;
    buildTree();
    animating = true;
    startTime = null;
    rafId     = requestAnimationFrame(drawFrame);
  }
  setTimeout(pour, 3600);
  setInterval(pour, 10000);
})();


/* ---- CHATBOT ---- */
(function () {
  const btn      = document.getElementById('chatBtn');
  const panel    = document.getElementById('chatPanel');
  const closeBtn = document.getElementById('chatClose');
  const messages = document.getElementById('chatMessages');
  const input    = document.getElementById('chatInput');
  const send     = document.getElementById('chatSend');
  if (!btn || !panel) return;

  let opened = false;

  function togglePanel() {
    opened = !opened;
    panel.classList.toggle('open', opened);
    if (opened && messages.children.length === 0) {
      addMsg('bot', "Hey! I'm the Epoxy YYC assistant. Ask me anything about epoxy flooring — what it is, how long it lasts, costs, you name it.");
    }
    if (opened) setTimeout(() => input.focus(), 320);
  }

  btn.addEventListener('click', togglePanel);
  closeBtn.addEventListener('click', togglePanel);

  function addMsg(type, text) {
    const div = document.createElement('div');
    div.className = 'chat-msg chat-msg--' + type;
    div.textContent = text;
    messages.appendChild(div);
    messages.scrollTop = messages.scrollHeight;
  }

  function botReply(text) {
    setTimeout(() => addMsg('bot', text), 550);
  }

  const responses = [
    { re: /\b(hi|hey|hello|howdy|sup)\b/i,
      reply: "Hey! Great to hear from you. Ask me anything about epoxy flooring — I'm here to help." },

    { re: /what.*(is|are|does) epoxy|epoxy flooring\??|explain epoxy/i,
      reply: "Epoxy flooring is a durable coating bonded directly to concrete. It cures into a hard, glossy surface that resists chemicals, stains, and heavy traffic. Popular for garages, basements, warehouses, and commercial spaces." },

    { re: /\b(how long|lifespan|last|durable|durability|years)\b/i,
      reply: "With proper prep and quality materials, epoxy flooring lasts 10–20 years. The key is surface prep — we grind the concrete and repair cracks before applying anything, which is why our floors don't peel." },

    { re: /\b(cost|price|pricing|how much|expensive|rate|estimate|budget)\b/i,
      reply: "Pricing depends on floor size and condition. Residential garages typically run $3–$7 per sq ft; basements and commercial floors vary. We offer free no-pressure quotes — just reach out and we'll size it up." },

    { re: /\bgarage\b/i,
      reply: "Garage epoxy is our most popular service. It's oil-resistant, easy to clean, and makes your garage look like a showroom. Most single garages are done in 1–2 days." },

    { re: /\bbasement\b/i,
      reply: "Basement epoxy is great for gyms, finished basements, or utility areas. We test for moisture first — moisture is epoxy's biggest enemy and we never skip that step." },

    { re: /\b(commercial|warehouse|industrial|retail|office)\b/i,
      reply: "We handle commercial projects of all sizes — warehouses, retail floors, restaurants, offices. Commercial epoxy is built for heavy traffic and forklift use. Timeline and price depend on square footage." },

    { re: /\bmetallic\b/i,
      reply: "Metallic epoxy uses pigments to create a flowing, marble-like effect that's totally unique — no two floors look the same. It's stunning in basements, showrooms, and anywhere you want to impress." },

    { re: /how long.*(take|install|apply|done|dry|cure)|install.*(time|days)/i,
      reply: "Most residential jobs take 1–3 days: day one is grinding and prep, day two is application, day three (if needed) is topcoat. We'll give you a precise timeline in your quote." },

    { re: /\b(slip|slippery|safe|grip|anti.?slip)\b/i,
      reply: "Standard epoxy can be slippery when wet. We offer anti-slip additives and textured topcoats for garages and commercial spaces. Just mention it and we'll include it." },

    { re: /\b(peel|peeling|chip|crack|fail)\b/i,
      reply: "Peeling is almost always caused by poor surface prep or moisture. We grind the concrete, repair cracks, and apply moisture barriers before any epoxy goes down — that's how we prevent it." },

    { re: /\b(warranty|guarantee)\b/i,
      reply: "We stand behind our work. Ask about our warranty when you get your quote — we'll give you the specifics based on floor type and finish." },

    { re: /\b(quote|contact|call|reach|phone|email|book|schedule|appointment)\b/i,
      reply: "You can reach us at 403-667-0841 or 825-559-4000. Or scroll down to our contact form and we'll get back to you within 24 hours. No pressure, no obligation." },

    { re: /\b(calgary|yyc|local|area|where|location)\b/i,
      reply: "We're Calgary-based and serve the entire Calgary area and surrounding communities. Not sure if we cover your location? Just give us a call." },
  ];

  function handleInput() {
    const text = input.value.trim();
    if (!text) return;
    addMsg('user', text);
    input.value = '';
    const match = responses.find(r => r.re.test(text));
    botReply(match
      ? match.reply
      : "Good question! For specifics, give us a call at 403-667-0841 or scroll down to our contact form — we're happy to help.");
  }

  send.addEventListener('click', handleInput);
  input.addEventListener('keydown', e => { if (e.key === 'Enter') handleInput(); });
})();
