# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

Project overview
- Stack: Python 3.10+, Flask. Static frontend served from public/; backend exposes a single JSON API to summarize a remote page.
- Entrypoint: app.py runs a Flask dev server (debug=True) and serves index.html at /. Static assets are under public/.
- API: POST /api/summarize accepts {"url": "https://..."} and responds with { "title": string, "summary": string[], "url": string }.
- Summarization: simple extractive approach using token frequency. Backend fetches HTML (urllib) with a custom User-Agent, strips tags/scripts/styles, splits into sentences, scores them by word frequency (English+Spanish stopwords), and returns top-N sentences in original order. A 2 MB cap protects against excessive downloads.

Architecture and flow
- Backend (app.py)
  - Routes:
    - GET / → serves public/index.html via app.send_static_file; static files are mounted at the root (e.g., /script.js, /styles.css).
    - POST /api/summarize → validates input URL (http/https), downloads HTML with urllib and a custom User-Agent, enforces a ~2MB cap, decodes per response charset or utf-8 fallback, extracts <title>, strips tags/scripts/styles, summarizes, and returns JSON.
  - Extractive summary algorithm:
    - html_to_text: remove <script>/<style>, strip tags, collapse whitespace.
    - sentence_split: split on punctuation boundaries and drop very short sentences (<5 words).
    - word frequency: tokenize unicode words, lowercase, remove English+Spanish stopwords, count frequencies.
    - scoring: for each sentence, score = sum(token_freq) / (1 + token_count) to normalize by length; take top N by score, then restore original order. API uses max_sentences=5.
- Frontend (public/)
  - index.html: simple form that posts a URL to /api/summarize and displays a title and an ordered list of sentences.
  - script.js: fetch('/api/summarize', { method: 'POST', headers: JSON, body: {url} }); on non-2xx, shows server error text; on success, renders title and summary list.
  - styles.css: basic layout; no build step or bundler involved.

Common commands
- Create and activate a virtual environment:
```bash path=null start=null
python3 -m venv .venv
source .venv/bin/activate
```

- Install dependencies:
```bash path=null start=null
pip install -r requirements.txt
```

- Run the development server:
```bash path=null start=null
python app.py
# then open http://localhost:5000
```

- Call the summarize API from the terminal:
```bash path=null start=null
curl -sS -X POST \
  -H 'Content-Type: application/json' \
  -d '{"url":"https://example.com"}' \
  http://localhost:5000/api/summarize | jq .
```

- Build: none — static frontend is served directly from public/; there is no bundling step.

Notes for agents
- There is no configured linter or test framework in this repo at present.
- The root route (/) serves public/index.html. Static files are mounted at the web root (e.g., /script.js, /styles.css).
- Network behavior: backend downloads the target URL server-side to avoid browser CORS issues; failures or oversize responses return 4xx/5xx with error text.

Key files
- app.py — Flask app, routes, HTML fetching, text cleaning, and summarization logic.
- public/index.html, public/script.js, public/styles.css — UI to input a URL, call /api/summarize, and render results.
- requirements.txt — Flask runtime dependency.

Essential README points (condensed)
- Requisitos: Python 3.10+
- Instalación: pip install -r requirements.txt
- Ejecutar: python app.py y abre http://localhost:5000
- API: POST /api/summarize body {"url":"https://..."} → {"title": "...", "summary": ["..."], "url": "..."}
- Notas: No usa servicios externos de IA; el backend realiza la extracción y resumen.
