const { esc, countUp, reduce, readJSON } = window.PP;
let items = [], filter = 'all';
const riskCls = r => r === 'High' ? 'high' : r === 'Medium' ? 'mid' : 'low';

function drawRows() {
  const body = document.querySelector('#tbl tbody'); body.innerHTML = '';
  const shown = items.filter(i => filter === 'all' || i.risk_level === filter);
  document.getElementById('empty').classList.toggle('hidden', items.length > 0);
  document.getElementById('tbl').classList.toggle('hidden', shown.length === 0 && items.length === 0);
  shown.forEach(i => {
    const c = riskCls(i.risk_level);
    body.insertAdjacentHTML('beforeend', `<tr>
      <td>${esc(i.created_at)}</td><td title="${esc(i.filename)}">${esc(i.filename)}</td><td>${esc(i.media_type)}</td>
      <td><div class="pbar"><b>${i.ai_probability}%</b><div class="bar"><i class="${c}" data-w="${i.ai_probability}"></i></div></div></td>
      <td><span class="badge ${c}">${esc(i.verdict)}</span></td>
      <td class="rowact"><a href="/?id=${esc(i.id)}">View</a><a href="/api/report/${esc(i.id)}/pdf">PDF</a><a href="#" class="del" data-del="${esc(i.id)}">Delete</a></td></tr>`);
  });
  requestAnimationFrame(() => requestAnimationFrame(() => body.querySelectorAll('.bar i').forEach(el => el.style.width = el.dataset.w + '%')));
  body.querySelectorAll('[data-del]').forEach(a => a.onclick = async e => {
    e.preventDefault();
    if (confirm('Delete this analysis?')) { await fetch('/api/history/' + a.dataset.del, { method: 'DELETE' }); load(); }
  });
}

async function load() {
  let d;
  try { d = await readJSON(await fetch('/api/history')); }
  catch (e) { const em = document.getElementById('empty'); em.classList.remove('hidden'); em.querySelector('p').textContent = e.message; em.querySelector('.btn').classList.add('hidden'); return; }
  const s = d.stats; items = d.items;
  const cards = [['Total analyses', s.total, '', ''], ['Likely AI / fake', s.ai_detected, 'high', ''], ['Suspicious', s.suspicious, 'mid', ''],
                 ['Likely authentic', s.authentic, 'low', ''], ['Avg AI probability', s.avg_ai_probability, '', '%']];
  document.getElementById('stats').innerHTML = cards.map(x => `<div class="stat ${x[2]}"><b data-to="${x[1]}" data-sfx="${x[3]}">0${x[3]}</b><small>${x[0]}</small></div>`).join('');
  document.querySelectorAll('.stat b').forEach(b => countUp(b, b.dataset.to, { suffix: b.dataset.sfx, dur: 1100, dec: b.dataset.sfx ? 1 : 0 }));

  const t = Math.max(1, s.ai_detected + s.suspicious + s.authentic);
  document.getElementById('dist').innerHTML = [['high', s.ai_detected], ['mid', s.suspicious], ['low', s.authentic]]
    .filter(([c, n]) => n > 0).map(([c, n]) => `<i class="${c}" data-w="${n / t * 100}" title="${n}"></i>`).join('');
  document.getElementById('distCard').classList.toggle('hidden', s.total === 0);
  requestAnimationFrame(() => requestAnimationFrame(() => document.querySelectorAll('#dist i').forEach(el => el.style.width = el.dataset.w + '%')));
  drawRows();
}

document.getElementById('filters').addEventListener('click', e => {
  const b = e.target.closest('[data-f]'); if (!b) return;
  filter = b.dataset.f;
  document.querySelectorAll('.chipbtn').forEach(x => x.classList.toggle('on', x === b));
  drawRows();
});
load();
