/* shared helpers: escaping, count-up, theme toggle, lightbox */
(function () {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));

  function countUp(el, to, opt = {}) {
    const { dur = 1400, suffix = '', dec = 0 } = opt;
    to = Number(to) || 0;
    if (reduce || !el) { if (el) el.textContent = to.toFixed(dec) + suffix; return; }
    const t0 = performance.now();
    (function tick(now) {
      const p = Math.min(1, (now - t0) / dur), e = 1 - Math.pow(1 - p, 4);
      el.textContent = (to * e).toFixed(dec) + suffix;
      if (p < 1) requestAnimationFrame(tick);
    })(t0);
  }

  document.addEventListener('DOMContentLoaded', () => {
    const btn = document.getElementById('themeBtn');
    if (btn) btn.addEventListener('click', () => {
      const next = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
      document.documentElement.dataset.theme = next;
      try { localStorage.setItem('pp-theme', next); } catch (e) {}
    });

    const lb = document.getElementById('lightbox');
    if (lb) {
      const close = () => lb.classList.add('hidden');
      document.getElementById('lbClose').onclick = close;
      lb.addEventListener('click', e => { if (e.target === lb) close(); });
      document.addEventListener('keydown', e => { if (e.key === 'Escape') close(); });
      window.PP.openLightbox = (src, cap) => {
        document.getElementById('lbImg').src = src;
        document.getElementById('lbImg').alt = cap || '';
        document.getElementById('lbCap').textContent = cap || '';
        lb.classList.remove('hidden');
      };
    }
  });

  // Read a fetch Response as JSON; if the server sent HTML (404/500 page) explain it instead of crashing.
  async function readJSON(r) {
    const txt = await r.text();
    try { return JSON.parse(txt); }
    catch (e) {
      const t = (txt.match(/<title>([^<]*)<\/title>/i) || [])[1];
      throw new Error(`Server returned an error page (HTTP ${r.status}${t ? ': ' + t.trim() : ''}) instead of JSON. Check the terminal running app.py for the traceback.`);
    }
  }

  window.PP = { esc, countUp, reduce, readJSON };
})();
