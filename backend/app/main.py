from typing import Optional
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from app.data import OFFICES, KEYWORDS, CANDIDATES

app = FastAPI(title="Education Budget Collector API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:5174",
    "http://127.0.0.1:5174",
    "http://localhost:5175",
    "http://127.0.0.1:5175",],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"ok": True}

@app.get("/offices")
def list_offices():
    return OFFICES

@app.get("/keywords")
def list_keywords():
    return KEYWORDS

@app.get("/candidates")
def list_candidates(q: str = "", category: str = "전체"):
    rows = CANDIDATES
    if q:
        q_lower = q.lower()
        rows = [
            r for r in rows
            if q_lower in f"{r['office']} {r['title']} {r['category']} {' '.join(r['keywords'])}".lower()
        ]
    if category != "전체":
        rows = [r for r in rows if category in r["category"]]
    return rows

@app.post("/candidates/{candidate_id}/status")
def update_candidate_status(candidate_id: str, status: str = Query(...)):
    for row in CANDIDATES:
        if row["id"] == candidate_id:
            row["status"] = status
            return row
    return {"error": "not_found"}

# @app.post("/collector/run")
# def run_collector(limit_per_office: int = 30):
#     results = []
#     for office in OFFICES:
#         results.extend(discover_links(office, limit=limit_per_office))
#     return {
#         "count": len(results),
#         "results": results
#     }

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from pydantic import BaseModel
from rag.generator import ask

class ChatRequest(BaseModel):
    query: str
    region: Optional[str] = None
    n_results: int = 5

@app.post("/chat")
def chat(req: ChatRequest):
    result = ask(req.query, region=req.region, n_results=req.n_results)
    return result