const form = document.getElementById('form');
const urlInput = document.getElementById('url');
const result = document.getElementById('result');
const titleEl = document.getElementById('title');
const summaryEl = document.getElementById('summary');
const errorEl = document.getElementById('error');

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  errorEl.classList.add('hidden');
  result.classList.add('hidden');
  titleEl.textContent = '';
  summaryEl.innerHTML = '';

  const url = urlInput.value.trim();
  if (!url) return;

  try {
    const resp = await fetch('/api/summarize', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ url }),
    });

    if (!resp.ok) {
      const errText = await resp.text();
      throw new Error(errText || 'Error al resumir la URL');
    }

    const data = await resp.json();
    titleEl.textContent = data.title || 'Sin título';
    (data.summary || []).forEach((s) => {
      const li = document.createElement('li');
      li.textContent = s;
      summaryEl.appendChild(li);
    });
    result.classList.remove('hidden');
  } catch (err) {
    errorEl.textContent = err.message || String(err);
    errorEl.classList.remove('hidden');
  }
});
