import os
import json
import logging
from pathlib import Path
from dotenv import load_dotenv
import chromadb
from chromadb.utils import embedding_functions

load_dotenv()

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger(__name__)

DATA_PATH = "data/raw/notices.json"
CHROMA_PATH = os.environ.get("CHROMA_DB_PATH", "data/chroma")
COLLECTION_NAME = "edu_notices"


def get_collection():
    client = chromadb.PersistentClient(path=CHROMA_PATH)
    ef = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name="paraphrase-multilingual-MiniLM-L12-v2"
    )
    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        embedding_function=ef,
        metadata={"hnsw:space": "cosine"}
    )


def build_index(force: bool = False):
    Path(CHROMA_PATH).mkdir(parents=True, exist_ok=True)
    with open(DATA_PATH, encoding="utf-8") as f:
        notices = json.load(f)
    collection = get_collection()
    if not force and collection.count() >= len(notices):
        log.info(f"이미 인덱싱됨: {collection.count()}건")
        return collection
    log.info(f"임베딩 시작: {len(notices)}건")
    batch_size = 100
    for i in range(0, len(notices), batch_size):
        batch = notices[i:i+batch_size]
        ids = [f"notice_{i+j}" for j in range(len(batch))]
        documents = [f"{n['title']}\n{n.get('content', '')[:500]}" for n in batch]
        metadatas = [{
            "region": n.get("region", ""),
            "office": n.get("office", ""),
            "title": n.get("title", ""),
            "date": n.get("date", ""),
            "url": n.get("url", ""),
        } for n in batch]
        collection.upsert(ids=ids, documents=documents, metadatas=metadatas)
        log.info(f"  {i+len(batch)}/{len(notices)}건 완료")
    log.info(f"✅ 인덱싱 완료: {collection.count()}건")
    return collection


if __name__ == "__main__":
    build_index(force=True)