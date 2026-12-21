"""Read-only retrieval strategies used by evaluation experiments."""
import time


def retrieve(db, query, k, strategy="dense", candidate_count=20, reranker=None):
    start = time.perf_counter()
    limit = k if strategy == "dense" else max(k, candidate_count)
    rows = db.similarity_search_with_score(query, k=limit)
    candidates = [{"document": doc, "original_rank": i, "similarity_score": float(score)} for i, (doc, score) in enumerate(rows, 1)]
    if strategy == "rerank":
        if reranker is None:
            raise ValueError("Reranker is not initialized.")
        scores = reranker.predict([(query, item["document"].page_content) for item in candidates]) if candidates else []
        for item, score in zip(candidates, scores):
            item["reranking_score"] = float(score)
        candidates.sort(key=lambda item: item["reranking_score"], reverse=True)
    for index, item in enumerate(candidates, 1):
        item["final_rank"] = index
    return candidates[:k], time.perf_counter() - start
