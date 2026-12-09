from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def retrieve(query, sources, top_k=6):
    docs = []
    for source in sources:
        for index, chunk in enumerate(source.get("chunks", [])):
            docs.append({"source": source["name"], "index": index + 1, "text": chunk})
    if not docs:
        return "No source text is available."
    corpus = [d["text"] for d in docs]
    try:
        vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        matrix = vectorizer.fit_transform(corpus + [query])
        scores = cosine_similarity(matrix[-1], matrix[:-1]).ravel()
        best = scores.argsort()[::-1][:top_k]
        selected = [docs[i] for i in best if scores[i] > 0]
    except ValueError:
        selected = docs[:top_k]
    if not selected:
        selected = docs[:min(top_k, len(docs))]
    return "\n\n".join(
        f"[Source: {d['source']} | chunk {d['index']}]\n{d['text']}" for d in selected
    )
