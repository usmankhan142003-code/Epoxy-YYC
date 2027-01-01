// Plays the walk-through film at any frame, forwards or backwards, as fast as the page is scrolled.
// Frames are decoded straight from the mp4 in groups of 12; browsers without that decoder seek a normal video instead.
class Film {
  constructor(name, ready) {
    this.cache = new Map(); this.bytes = 0; this.want = 0; this.dir = 1; this.busy = false; this.ready = ready; this.small = name === 'p';
    this.start(name).catch(e => { console.warn('film', e); this.failed = true; });
  }
  async start(name) {
    // opened by double-clicking index.html: browsers block fetch there, so play the film file directly
    if (location.protocol === 'file:') return this.video(`film/${name}.mp4`);
    const m = this.meta = await (await fetch(`film/${name}.json`)).json(); this.n = m.pos.length;
    const r = await fetch(`film/${name}.mp4`); if (!r.ok) throw Error('film ' + r.status);
    this.buf = new Uint8Array(m.size);
    const desc = new Uint8Array(m.desc.match(/../g).map(h => parseInt(h, 16)));
    this.config = { codec: m.codec, description: desc, codedWidth: this.small ? 1280 : 1920, codedHeight: this.small ? 720 : 1080, optimizeForLatency: true };
    let ok = false; try { ok = 'VideoDecoder' in window && (await VideoDecoder.isConfigSupported(this.config)).supported; } catch {}
    if (ok) this.mode = 'frames';
    const rd = r.body.getReader();
    for (;;) { const { done, value } = await rd.read(); if (done) break; this.buf.set(value, this.bytes); this.bytes += value.length; this.ready(this.bytes / m.size); this.pump(); }
    this.done = true; this.ready(1);
    if (!ok) this.video();
  }
  video(src) {
    const v = this.v = document.createElement('video'); v.muted = true; v.playsInline = true; v.preload = 'auto'; v.src = src || URL.createObjectURL(new Blob([this.buf], { type: 'video/mp4' })); v.addEventListener('error', () => { this.failed = true; });
    v.addEventListener('loadeddata', () => { this.mode = 'video'; this.done = true; this.dirty = true; this.ready(1); this.pump(); }); v.addEventListener('seeked', () => { this.shown = this.seeking; this.dirty = true; this.busy = false; this.pump(); }); v.load();
  }
  open() {
    this.dec = new VideoDecoder({
      output: f => { const i = Math.round(f.timestamp / 1000); this.waiting.push(createImageBitmap(f).then(b => { this.cache.get(i)?.close(); this.cache.set(i, b); this.dirty = true; }).finally(() => f.close())); },
      error: e => { console.warn('decoder', e); this.dec = null; this.busy = false; if (++this.errors > 3 && !this.v) { this.mode = ''; const w = setInterval(() => { if (this.done) { clearInterval(w); this.video(); } }, 200); } }
    }); this.dec.configure(this.config);
  }
  errors = 0; waiting = [];
  has(g) { const G = this.meta.gop, e = Math.min(this.n, (g + 1) * G); for (let i = g * G; i < e; i++) if (!this.cache.has(i)) return false; return true; }
  got(g) { const e = Math.min(this.n, (g + 1) * this.meta.gop) - 1; return this.meta.pos[e] + this.meta.len[e] <= this.bytes; }
  seek(f) { f = Math.max(0, Math.min((this.n || 1e9) - 1, Math.round(f))); if (f !== this.want) this.dir = f > this.want ? 1 : -1; this.want = f; this.pump(); }
  async pump() {
    if (this.busy || !this.mode) return;
    if (this.mode === 'video') { if (this.shown === this.want) return; this.busy = true; this.seeking = this.want; this.v.currentTime = (this.want + .5) / 30; return; }
    const G = this.meta.gop, last = Math.ceil(this.n / G) - 1, g = Math.floor(this.want / G), keep = this.small ? 1 : 1, near = [g, g + this.dir, g - this.dir].filter(x => x >= 0 && x <= last);
    for (const [i, b] of this.cache) if (Math.abs(Math.floor(i / G) - g) > keep) { b.close(); this.cache.delete(i); }
    const go = near.find(x => !this.has(x) && this.got(x)); if (go === undefined) return;
    this.busy = true;
    try {
      if (!this.dec || this.dec.state === 'closed') this.open();
      this.waiting = [];
      for (let i = go * G; i < Math.min(this.n, (go + 1) * G); i++) this.dec.decode(new EncodedVideoChunk({ type: i % G ? 'delta' : 'key', timestamp: i * 1000, data: this.buf.subarray(this.meta.pos[i], this.meta.pos[i] + this.meta.len[i]) }));
      await this.dec.flush(); await Promise.all(this.waiting); this.errors = 0;
    } catch (e) { if (this.dec && this.dec.state !== 'closed') try { this.dec.close(); } catch {} this.dec = null; this.errors++; }
    this.busy = false; if (this.errors < 4) this.pump();
  }
  // the closest frame that is ready to draw
  get(f) {
    if (this.mode === 'video') return this.v.readyState > 1 ? this.v : null;
    f = Math.round(f); for (let d = 0; d < 30; d++) { const a = this.cache.get(f - d) || this.cache.get(f + d); if (a) { this.shown = this.cache.has(f - d) ? f - d : f + d; return a; } } return null;
  }
}
