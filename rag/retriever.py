import os
import re
import logging
from dotenv import load_dotenv
from rag.embedder import get_collection

load_dotenv()

log = logging.getLogger(__name__)


def retrieve(query: str, n_results: int = 5, region: str = None) -> list[dict]:
    """하이브리드 검색: 의미 + 키워드"""
    collection = get_collection()
    where = {"region": region} if region else None

    # 의미 검색으로 후보 많이 가져옴
    semantic_n = max(n_results * 4, 20)
    results = collection.query(
        query_texts=[query],
        n_results=semantic_n,
        where=where,
        include=["documents", "metadatas", "distances"]
    )

    candidates = {}
    for doc, meta, dist in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0]
    ):
        item = {
            "title": meta.get("title", ""),
            "office": meta.get("office", ""),
            "region": meta.get("region", ""),
            "date": meta.get("date", ""),
            "url": meta.get("url", ""),
            "content_snippet": doc[:500],
        }
        semantic_score = max(0, 1 - dist)
        candidates[item["title"]] = {
            "item": item,
            "semantic_score": semantic_score,
            "keyword_score": 0,
        }

    # 키워드 매칭 점수
    tokens = [t for t in re.findall(r'[가-힣a-zA-Z0-9]+', query) if len(t) >= 2]
    for data in candidates.values():
        item = data["item"]
        text = (item["title"] + " " + item["content_snippet"]).lower()
        keyword_hits = sum(text.count(token.lower()) for token in tokens)
        title_hits = sum(item["title"].lower().count(token.lower()) for token in tokens)
        data["keyword_score"] = keyword_hits + title_hits

    # 최종 점수
    max_kw = max((d["keyword_score"] for d in candidates.values()), default=1) or 1
    for data in candidates.values():
        normalized_kw = data["keyword_score"] / max_kw
        data["final_score"] = data["semantic_score"] * 0.6 + normalized_kw * 0.4

    sorted_items = sorted(candidates.values(), key=lambda x: x["final_score"], reverse=True)
    top_items = sorted_items[:n_results]

    notices = []
    for data in top_items:
        item = data["item"]
        item["score"] = round(data["final_score"], 3)
        notices.append(item)

    log.info(f"하이브리드 검색: '{query}' → {len(notices)}건")
    return notices