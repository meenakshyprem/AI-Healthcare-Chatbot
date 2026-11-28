import io
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

stores = {}  # session_id -> {"chunks", "vec", "matrix"}


def extract_text(filename, data):
    if filename.lower().endswith(".pdf"):
        reader = PdfReader(io.BytesIO(data))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    return data.decode("utf-8", errors="ignore")


def make_chunks(text, size=200, overlap=40):
    words = text.split()
    chunks = []
    for i in range(0, len(words), size - overlap):
        chunks.append(" ".join(words[i:i + size]))
    return chunks


def add_document(session_id, text):
    chunks = make_chunks(text)
    vec = TfidfVectorizer(stop_words="english")
    matrix = vec.fit_transform(chunks)
    stores[session_id] = {"chunks": chunks, "vec": vec, "matrix": matrix}
    return len(chunks)


def search(session_id, question, k=3):
    store = stores.get(session_id)
    if not store:
        return []
    q = store["vec"].transform([question])
    scores = cosine_similarity(q, store["matrix"])[0]
    top = scores.argsort()[::-1][:k]
    return [store["chunks"][i] for i in top]