const $ = id => document.getElementById(id);
const { esc, countUp, reduce, readJSON } = window.PP;
let chosen = null;

const qid = new URLSearchParams(location.search).get('id');
if (qid) document.body.classList.add('has-id');

/* ---------- hero specimen (decorative scan illustration) ---------- */
function initSpecimen() {
  const box = $('specimen'); if (!box) return;
  const W = 40, H = 50, S = 8, a = $('cvA'), b = $('cvB');
  a.width = b.width = W * S; a.height = b.height = H * S;
  const A = a.getContext('2d'), B = b.getContext('2d');
  let seed = 11; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const lerp = (x, y, t) => x + (y - x) * t, clamp = v => Math.max(0, Math.min(1, v));
  const duo = l => `rgb(${lerp(12, 205, l) | 0},${lerp(20, 214, l) | 0},${lerp(48, 246, l) | 0})`;
  const stops = [[18, 10, 58], [109, 40, 217], [244, 63, 117], [251, 191, 36]];
  const heat = v => { const t = clamp(v) * 3, i = Math.min(2, t | 0), f = t - i, p = stops[i], q = stops[i + 1];
    return `rgb(${lerp(p[0], q[0], f) | 0},${lerp(p[1], q[1], f) | 0},${lerp(p[2], q[2], f) | 0})`; };
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const nx = (x + .5) / W, ny = (y + .5) / H;
    const hx = (nx - .5) / .27, hy = (ny - .40) / .33, head = hx * hx + hy * hy;
    const sx = (nx - .5) / .5, sy = (ny - 1.04) / .30, sh = sx * sx + sy * sy;
    const neck = Math.abs(nx - .5) < .085 && ny > .62 && ny < .86;
    const inside = head < 1 || sh < 1 || neck;
    let l = inside ? .32 + .5 * (head < 1 ? 1 - head : .35) + .14 * (.5 - nx) + (rnd() - .5) * .07 : .07 + .05 * ny + (rnd() - .5) * .03;
    if (head < 1 && ny < .2) l *= .45;
    if (Math.abs(ny - .38) < .018 && (Math.abs(nx - .41) < .035 || Math.abs(nx - .59) < .035)) l = .1;
    if (Math.abs(ny - .565) < .014 && Math.abs(nx - .5) < .06) l = .22;
    A.fillStyle = duo(clamp(l)); A.fillRect(x * S, y * S, S, S);
    const edge = Math.abs(head - 1) < .2 ? .55 : 0, patch = Math.hypot(nx - .5, ny - .56) < .13 ? .5 : 0;
    B.fillStyle = heat((inside ? .1 : .04) + rnd() * .3 + edge + patch); B.fillRect(x * S, y * S, S, S);
  }
  const chips = [[$('ch1'), 8, 30], [$('ch2'), 48, 82], [$('ch3'), 55, 93]];
  const tick = () => chips.forEach(([el, lo, hi]) => el.textContent = Math.round(lo + Math.random() * (hi - lo)) + '%');
  if (reduce) { box.style.setProperty('--p', '55%'); return; }
  setInterval(tick, 2400);
  const t0 = performance.now();
  (function loop(now) {
    const ph = ((now - t0) / 6200) % 1, k = ph < .5 ? ph * 2 : (1 - ph) * 2, e = k < .5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
    box.style.setProperty('--p', (8 + e * 84).toFixed(2) + '%');
    requestAnimationFrame(loop);
  })(t0);
}
initSpecimen();

/* ---------- file selection ---------- */
function setFile(f) {
  if (!f) return;
  chosen = f;
  $('error').classList.add('hidden');
  const url = URL.createObjectURL(f);
  const isVideo = f.type.startsWith('video/');
  $('media').innerHTML = isVideo ? `<video src="${url}" controls></video>` : `<img src="${url}" alt="Selected file preview">`;
  $('fname').textContent = `${f.name} · ${(f.size / 1048576).toFixed(2)} MB`;
  $('preview').classList.remove('hidden');
  $('drop').classList.add('hidden');
  $('analyzeBtn').disabled = false;
}

const drop = $('drop');
$('file').addEventListener('change', e => setFile(e.target.files[0]));
$('changeBtn').addEventListener('click', () => $('file').click());
['dragenter', 'dragover'].forEach(ev => drop.addEventListener(ev, e => { e.preventDefault(); drop.classList.add('over'); }));
['dragleave', 'drop'].forEach(ev => drop.addEventListener(ev, e => { e.preventDefault(); drop.classList.remove('over'); }));
drop.addEventListener('drop', e => setFile(e.dataTransfer.files[0]));

/* ---------- analysis with live stage list ---------- */
const IMG_STAGES = ['Reading metadata & C2PA', 'Extracting sensor-noise residual', 'Computing frequency spectrum', 'Error level analysis', 'Texture & face consistency', 'Scoring and building report'];
const VID_STAGES = ['Sampling video frames', 'Reading metadata & C2PA', 'Noise and frequency per frame', 'Error level analysis', 'Face & temporal flicker check', 'Scoring and building report'];
let stageTimer = null;

function startStages(isVideo) {
  const list = isVideo ? VID_STAGES : IMG_STAGES;
  $('stages').innerHTML = list.map(s => `<li>${esc(s)}</li>`).join('');
  const items = [...$('stages').children]; let i = 0;
  const step = () => {
    items.forEach((li, n) => li.className = n < i ? 'done' : n === i ? 'now' : '');
    if (i < items.length - 1) i++;
  };
  step(); stageTimer = setInterval(step, isVideo ? 4200 : 900);
}
function finishStages() {
  clearInterval(stageTimer);
  [...$('stages').children].forEach(li => li.className = 'done');
}

$('analyzeBtn').addEventListener('click', async () => {
  if (!chosen) return;
  const isVideo = chosen.type.startsWith('video/');
  const fd = new FormData(); fd.append('file', chosen);
  $('analyzeBtn').disabled = true;
  $('status').classList.remove('hidden');
  $('error').classList.add('hidden');
  $('frame').classList.add('scanning');
  $('statusText').textContent = isVideo ? 'Analyzing video frames (this can take up to a minute)...' : 'Running forensic analysis...';
  startStages(isVideo);
  try {
    const r = await fetch('/api/analyze', { method: 'POST', body: fd });
    const d = await readJSON(r);
    if (!r.ok) throw new Error(d.error || 'Analysis failed');
    finishStages();
    await new Promise(res => setTimeout(res, reduce ? 0 : 450));
    history.replaceState(null, '', '/?id=' + d.id);
    render(d);
  } catch (e) {
    clearInterval(stageTimer);
    $('error').textContent = e.message; $('error').classList.remove('hidden');
  } finally {
    $('status').classList.add('hidden'); $('frame').classList.remove('scanning'); $('analyzeBtn').disabled = false;
  }
});

/* ---------- render result ---------- */
const EVIDENCE = {
  ela: ['Error Level Analysis', 'Bright patches recompress differently, a sign of editing.'],
  noise: ['Noise residual', 'Real sensors leave grainy, even noise. Generators leave smooth or patterned areas.'],
  spectrum: ['Frequency spectrum', 'Regular bright dots or grids point to up-sampling artifacts.'],
};

function render(d) {
  document.body.classList.remove('has-id');
  ['hero', 'uploadCard', 'method'].forEach(id => $(id).classList.add('hidden'));
  $('result').classList.remove('hidden');
  const cls = d.risk_level === 'High' ? 'high' : d.risk_level === 'Medium' ? 'mid' : 'low';
  $('verdictCard').dataset.risk = cls;

  const ring = $('ring'), C = 527.8;
  ring.style.strokeDashoffset = C;
  requestAnimationFrame(() => requestAnimationFrame(() => ring.style.strokeDashoffset = C * (1 - d.ai_probability / 100)));
  countUp($('aiPct'), d.ai_probability, { suffix: '%' });
  countUp($('aiPct2'), d.ai_probability, { suffix: '%', dur: 1100 });
  countUp($('realPct'), d.authentic_probability, { suffix: '%', dur: 1100 });
  $('conf').textContent = d.confidence;
  $('badge').textContent = d.risk_level + ' risk'; $('badge').className = 'badge ' + cls;
  $('verdictTitle').textContent = d.verdict;
  $('summary').textContent = d.summary;
  $('pdfBtn').href = d.pdf_url;

  $('signals').innerHTML = d.signals.map(s => {
    const sc = s.score;
    const c = sc === null ? 'na' : sc >= 60 ? 'high' : sc >= 35 ? 'mid' : 'low';
    return `<div class="sig"><div class="sig-top"><b>${esc(s.label)}</b><span data-n="${sc ?? ''}">${sc === null ? 'n/a' : '0%'}</span></div>
      <div class="bar"><i class="${c}" data-w="${sc ?? 0}"></i></div><small>${esc(s.detail)}</small></div>`;
  }).join('');
  requestAnimationFrame(() => requestAnimationFrame(() => {
    document.querySelectorAll('#signals .bar i').forEach((el, n) => setTimeout(() => el.style.width = el.dataset.w + '%', reduce ? 0 : 120 * n));
    document.querySelectorAll('#signals [data-n]').forEach((el, n) => { if (el.dataset.n !== '') setTimeout(() => countUp(el, el.dataset.n, { suffix: '%', dur: 1000 }), reduce ? 0 : 120 * n); });
  }));

  const orig = d.media_type === 'video' ? ['Representative frame', 'The frame used for the maps below.'] : ['Analysed image', 'The image exactly as it was analysed.'];
  const names = { original: orig, ...EVIDENCE };
  $('maps').innerHTML = Object.keys(names).filter(k => d.files[k]).map(k =>
    `<figure class="ev" data-src="${esc(d.files[k])}" data-cap="${esc(names[k][0])}" tabindex="0"><img src="${esc(d.files[k])}" alt="${esc(names[k][0])}" loading="lazy">
     <figcaption>${esc(names[k][0])}<small>${esc(names[k][1])}</small></figcaption></figure>`).join('');
  document.querySelectorAll('#maps .ev').forEach(f => {
    const open = () => window.PP.openLightbox(f.dataset.src, f.dataset.cap);
    f.addEventListener('click', open); f.addEventListener('keydown', e => { if (e.key === 'Enter') open(); });
  });

  if (d.files.frames) {
    $('framesCard').classList.remove('hidden');
    $('framesImg').src = d.files.frames;
    $('frameScores').textContent = 'Per-frame AI probability: ' + (d.frame_scores || []).map(f => `#${f.frame}: ${f.ai_probability}%`).join(' · ');
  }

  const m = d.metadata || {};
  const rows = [
    ['File name', d.filename], ['Type', d.media_type], ['Dimensions', `${d.width} × ${d.height}`],
    ['Size', (d.size_bytes / 1024).toFixed(1) + ' KB'], ['SHA-256', d.sha256, true], ['Analysed', d.created_at],
    ['Camera', m.camera || 'none'], ['Software', m.software || 'none'],
    ['AI markers in file', (m.ai_markers || []).join(', ') || 'none found'],
    ['Content credentials (C2PA)', m.content_credentials ? 'present' : 'not found'],
  ];
  $('meta').innerHTML = rows.map(r => `<tr><th>${esc(r[0])}</th><td>${r[2] ? `<span class="mono">${esc(r[1])}</span> <button type="button" class="link copy" data-copy="${esc(r[1])}">Copy</button>` : esc(r[1])}</td></tr>`).join('');
  document.querySelectorAll('[data-copy]').forEach(b => b.onclick = async () => {
    try { await navigator.clipboard.writeText(b.dataset.copy); b.textContent = 'Copied'; setTimeout(() => b.textContent = 'Copy', 1500); } catch (e) {}
  });
  window.scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' });
}

if (qid) fetch('/api/result/' + qid).then(r => r.ok ? readJSON(r) : Promise.reject()).then(render).catch(() => document.body.classList.remove('has-id'));
