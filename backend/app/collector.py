
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
import requests
import re
import urllib3
urllib3.disable_warnings()

HEADERS = {
    "User-Agent": "NE-Neungyule-EducationBudgetResearchBot/0.1"
}

TARGET_WORDS = [
    "디지털선도", "공지사항", "AI코스웨어", "코스웨어",
    "선도학교"
]

def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()

def same_domain(url: str, domain: str) -> bool:
    return urlparse(url).netloc.lower().endswith(domain.lower())

def discover_links(office: dict, limit: int = 80) -> list[dict]:
    """MVP 후보 링크 탐색기. 운영 단계에서는 교육청별 게시판 상세 규칙을 보강한다."""
    base_url = office["url"]
    domain = office["domain"]
    try:
        res = requests.get(
    base_url,
    headers=HEADERS,
    timeout=12,
    verify=False
)
        res.raise_for_status()
        if not res.encoding or res.encoding.lower() == "iso-8859-1":
            res.encoding = res.apparent_encoding
    except Exception as e:
        return [{
            "office": office["name"],
            "title": "수집 실패",
            "url": base_url,
            "score": 0,
            "hits": [],
            "status": f"error: {e}",
        }]

    soup = BeautifulSoup(res.text, "lxml")
    seen = set()
    rows = []

    for a in soup.find_all("a", href=True):
        title = normalize(a.get_text(" "))
        href = urljoin(base_url, a["href"])
        if not href.startswith("http") or not same_domain(href, domain):
            continue
        if href in seen:
            continue
        seen.add(href)

        # 수정 후
title_lower = title.lower()

# 제목이 너무 짧거나 없으면 제외
if len(title) < 2:
    continue

# 키워드는 제목에서만 검색 (URL 제외)
hits = [w for w in TARGET_WORDS if w in title_lower]

# URL 패턴은 보너스 점수만 (단독으로는 수집 안 됨)
url_bonus = 0
href_lower = href.lower()
if any(x in href_lower for x in ["board", "bbs", "notice", "news", "budget", "press", "plan"]):
    url_bonus = 1

# 제목에 키워드가 하나도 없으면 제외
if not hits:
    continue

score = len(hits) * 5 + url_bonus

        rows.append({
            "office": office["name"],
            "title": title or "(제목 없음)",
            "url": href,
            "score": score,
            "hits": hits,
            "status": "candidate",
        })
        if len(rows) >= limit:
            break

    return sorted(rows, key=lambda r: r["score"], reverse=True)
