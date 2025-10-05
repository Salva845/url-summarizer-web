from flask import Flask, request, jsonify, send_from_directory
import re
import urllib.request
import urllib.parse
from collections import Counter

app = Flask(__name__, static_folder="public", static_url_path="")

# --------------------------- Utilidades ---------------------------
USER_AGENT = "Mozilla/5.0 (compatible; URLSummarizer/1.0; +https://localhost)"
MAX_DOWNLOAD_BYTES = 2_000_000  # ~2MB para limitar tamaños excesivos

SPANISH_STOPWORDS = {
    "a","ante","bajo","cabe","con","contra","de","desde","durante","en","entre","hacia","hasta","mediante","para","por","según","sin","so","sobre","tras",
    "el","la","los","las","un","una","unos","unas","y","o","u","que","es","son","ser","fue","fueron","se","su","sus","del","al","como","más","menos","muy",
}
ENGLISH_STOPWORDS = {
    "a","an","the","and","or","but","if","then","else","for","to","of","in","on","at","by","is","are","was","were","be","been","being","this","that","with",
}
STOPWORDS = SPANISH_STOPWORDS | ENGLISH_STOPWORDS


def is_valid_url(url: str) -> bool:
    try:
        parsed = urllib.parse.urlparse(url)
        return parsed.scheme in {"http", "https"} and bool(parsed.netloc)
    except Exception:
        return False


def download(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = resp.read(MAX_DOWNLOAD_BYTES + 1)
        if len(data) > MAX_DOWNLOAD_BYTES:
            raise ValueError("El contenido es demasiado grande")
        # Intentar decodificar con charset del header, si existe
        charset = resp.headers.get_content_charset() or "utf-8"
        try:
            return data.decode(charset, errors="ignore")
        except Exception:
            return data.decode("utf-8", errors="ignore")


def extract_title(html: str) -> str:
    m = re.search(r"<title[^>]*>(.*?)</title>", html, flags=re.IGNORECASE | re.DOTALL)
    if not m:
        return ""
    title = re.sub(r"\s+", " ", m.group(1)).strip()
    title = re.sub(r"<[^>]+>", "", title)
    return title


def html_to_text(html: str) -> str:
    # Eliminar scripts/estilos y tags
    html = re.sub(r"<script[\s\S]*?</script>", " ", html, flags=re.IGNORECASE)
    html = re.sub(r"<style[\s\S]*?</style>", " ", html, flags=re.IGNORECASE)
    text = re.sub(r"<[^>]+>", " ", html)
    text = re.sub(r"&nbsp;", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def sentence_split(text: str) -> list[str]:
    # División simple por puntuación.
    parts = re.split(r"(?<=[.!?¡¿])\s+", text)
    # Limpiar y filtrar sentencias muy cortas
    sentences = [s.strip() for s in parts if len(s.strip().split()) >= 5]
    return sentences


def summarize(text: str, max_sentences: int = 3) -> list[str]:
    # Frecuencia de palabras simple (sin lematización). Compatible con unicode usando isalpha().
    word_tokens = [t for t in re.findall(r"[\w]+", text, flags=re.UNICODE) if t.isalpha()]
    words_lower = [w.lower() for w in word_tokens]
    freq = Counter(w for w in words_lower if w not in STOPWORDS and len(w) > 2)

    sentences = sentence_split(text)
    if not sentences:
        return []

    def score_sentence(s: str) -> float:
        tokens = [t for t in re.findall(r"[\w]+", s.lower(), flags=re.UNICODE) if t.isalpha()]
        return sum(freq.get(t, 0) for t in tokens) / (1 + len(tokens))

    ranked = sorted(((score_sentence(s), idx, s) for idx, s in enumerate(sentences)), reverse=True)
    top = sorted(ranked[:max_sentences], key=lambda x: x[1])  # mantener orden original
    return [s for _, _, s in top]

# --------------------------- Rutas ---------------------------
@app.get("/")
def root():
    return app.send_static_file("index.html")

@app.post("/api/summarize")
def api_summarize():
    data = request.get_json(silent=True) or {}
    url = (data.get("url") or "").strip()
    if not is_valid_url(url):
        return ("URL inválida. Use http(s)://...", 400)
    try:
        html = download(url)
        title = extract_title(html) or "Sin título"
        text = html_to_text(html)
        summary = summarize(text, max_sentences=5)
        return jsonify({"url": url, "title": title, "summary": summary})
    except Exception as e:
        return (str(e), 500)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
