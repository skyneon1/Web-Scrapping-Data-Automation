const api = (path, opts = {}) => fetch(`${window.API_BASE}${path}`, opts).then(r => r.json());

async function scrapeTC() {
  setStatus('Scraping TechCrunch...');
  const res = await api('/scrape/techcrunch', { method: 'POST' });
  setStatus(`Inserted ${res.inserted} of ${res.fetched}`);
  await refresh();
}

async function scrapeROK() {
  setStatus('Scraping RemoteOK...');
  const res = await api('/scrape/remoteok', { method: 'POST' });
  setStatus(`Inserted ${res.inserted} of ${res.fetched}`);
  await refresh();
}

async function scrapeURL() {
  const url = document.querySelector('#generic-url').value.trim();
  const selector = document.querySelector('#generic-selector').value.trim();
  const source = document.querySelector('#generic-source').value.trim();
  if (!url) {
    setStatus('Please enter a URL');
    return;
  }
  setStatus('Scraping URL...');
  const body = { url };
  if (selector) body.selector = selector;
  if (source) body.source = source;
  const res = await fetch(`${window.API_BASE}/scrape/url`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body)
  }).then(r => r.json());
  setStatus(`Inserted ${res.inserted} of ${res.fetched}`);
  await refresh();
}

async function loadItems() {
  const q = document.querySelector('#search').value.trim();
  const source = document.querySelector('#source').value;
  const params = new URLSearchParams();
  if (q) params.set('q', q);
  if (source) params.set('source', source);
  const items = await api('/items' + (params.toString() ? `?${params.toString()}` : ''));
  renderItems(items);
}

async function loadStats() {
  const data = await api('/stats/sources');
  renderChart(data);
}

function renderItems(items) {
  const tbody = document.querySelector('#items tbody');
  tbody.innerHTML = '';
  for (const it of items) {
    const tr = document.createElement('tr');
    tr.innerHTML = `
      <td>${it.source ?? ''}</td>
      <td>${escapeHtml(it.title ?? '')}</td>
      <td>${escapeHtml(it.company ?? '')}</td>
      <td><a href="${it.link}" target="_blank">link</a></td>
      <td>${new Date(it.created_at).toLocaleString()}</td>
    `;
    tbody.appendChild(tr);
  }
}

let chart;
function renderChart(obj) {
  const labels = Object.keys(obj);
  const values = Object.values(obj);
  const ctx = document.getElementById('chart');
  if (chart) chart.destroy();
  chart = new Chart(ctx, {
    type: 'bar',
    data: {
      labels,
      datasets: [{ label: 'Count', data: values, backgroundColor: 'skyblue' }]
    },
    options: { responsive: true, plugins: { legend: { display: false } } }
  });
}

function setStatus(msg) {
  document.getElementById('status').textContent = msg;
}

function escapeHtml(s) {
  return s.replace(/[&<>"]+/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
}

async function refresh() {
  await Promise.all([loadItems(), loadStats()]);
}

window.addEventListener('DOMContentLoaded', () => {
  document.getElementById('btn-scrape-tc').addEventListener('click', scrapeTC);
  document.getElementById('btn-scrape-rok').addEventListener('click', scrapeROK);
  document.getElementById('btn-scrape-url').addEventListener('click', scrapeURL);
  document.getElementById('btn-refresh').addEventListener('click', refresh);
  refresh();
});


