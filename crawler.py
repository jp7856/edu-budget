"""
17개 시도교육청 공지사항 크롤러 (Playwright 기반)
사용법: python -m crawler.crawler
"""

import json
import time
import logging
from datetime import datetime
from dataclasses import dataclass, asdict
from pathlib import Path
from playwright.sync_api import sync_playwright, Page

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("logs/crawl.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)
log = logging.getLogger(__name__)

OFFICES = [
    {
        "name": "서울특별시교육청", "region": "서울",
        "list_url": "https://www.sen.go.kr/user/bbs/BD_selectBbsList.do?q_rowPerPage=10&q_currPage={page}&q_sortName=&q_sortOrder=&q_searchKeyTy2=1005&q_searchStartDt=&q_searchEndDt=&q_bbsSn=1100&q_bbsDocNo=&q_clsfNo=&q_searchKeyTy=ttl___1002&q_searchVal=",
        "base_url": "https://www.sen.go.kr",
        "item_selector": "table tbody tr", "title_sel": "a", "date_sel": "td:nth-child(5)",
    },
    {
        "name": "부산광역시교육청", "region": "부산",
        "list_url": "https://www.pen.go.kr/main/na/ntt/selectNttList.do?mi=31659&bbsId=2282&pageIndex={page}",
        "base_url": "https://www.pen.go.kr",
        "item_selector": "table tbody tr", "title_sel": "a", "date_sel": "td:nth-child(4)",
    },
    {
        "name": "대구광역시교육청", "region": "대구",
        "list_url": "https://www.dge.go.kr/main/na/ntt/selectNttList.do?mi=5053&bbsId=1045&pageIndex={page}",
        "base_url": "https://www.dge.go.kr",
        "item_selector": "table tbody tr", "title_sel": "a", "date_sel": "td:nth-child(4)",
    },
    {
        "name": "인천광역시교육청", "region": "인천",
        "list_url": "https://www.ice.go.kr/ice/na/ntt/selectNttList.do?mi=10840&bbsId=1482&pageIndex={page}",
        "base_url": "https://www.ice.go.kr",
        "item_selector": "table tbody tr", "title_sel": "a", "date_sel": "td:nth-child(4)",
    },
    {
        "name": "광주광역시교육청", "region": "광주",
        "list_url": "https://www.gen.go.kr/xboard/board.php?tbnum=20&page={page}",
        "base_url": "https://www.gen.go.kr",
        "item_selector": "table tbody tr", "title_sel": "a", "date_sel": "td:nth-child(4)",
    },
    {
        "name": "대전광역시교육청", "region": "대전",
        "list_url": "https://www.dje.go.kr/boardCnts/list.do?boardID=450&m=030101&s=dje&page={page}",
        "base_url": "https://www.dje.go.kr",
        "item_selector": "table tbody tr", "title_sel": "a", "date_sel": "td:nth-child(4)",
    },
    {
        "name": "울산광역시교육청", "region": "울산",
        "list_url": "https://use.go.kr/user/bbs/BD_selectBbsList.do?q_rowPerPage=10&q_currPage={page}&q_bbsSn=1566",
        "base_url": "https://use.go.kr",
        "item_selector": "table tbody tr", "title_sel": "a", "date_sel": "td:nth-child(5)",
    },
    {
        "name": "세종특별자치시교육청", "region": "세종",
        "list_url": "https://www.sje.go.kr/sje/na/ntt/selectNttList.do?mi=52119&bbsId=103&pageIndex={page}",
        "base_url": "https://www.sje.go.kr",
        "item_selector": "table tbody tr", "title_sel": "a", "date_sel": "td:nth-child(4)",
    },
    {
        "name": "경기도교육청", "region": "경기",
        "list_url": "https://www.goe.go.kr/goe/na/ntt/selectNttList.do?mi=10100&bbsId=2012&pageIndex={page}",
        "base_url": "https://www.goe.go.kr",
        "item_selector": "table tbody tr", "title_sel": "a", "date_sel": "td:nth-child(4)",
    },
    {
        "name": "강원특별자치도교육청", "region": "강원",
        "list_url": "https://www.gwe.go.kr/main/bbs/list.do?key=bTIzMDcyMTA1NzM2MTU=&page={page}",
        "base_url": "https://www.gwe.go.kr",
        "item_selector": "table tbody tr", "title_sel": "a", "date_sel": "td:nth-child(4)",
    },
    {
        "name": "충청북도교육청", "region": "충북",
        "list_url": "https://www.cbe.go.kr/cbe/na/ntt/selectNttList.do?mi=11576&bbsId=1762&pageIndex={page}",
        "base_url": "https://www.cbe.go.kr",
        "item_selector": "table tbody tr", "title_sel": "a", "date_sel": "td:nth-child(4)",
    },
    {
        "name": "충청남도교육청", "region": "충남",
        "list_url": "http://www.cne.go.kr/boardCnts/list.do?boardID=46&m=021201&s=cne&page={page}",
        "base_url": "http://www.cne.go.kr",
        "item_selector": "table tbody tr", "title_sel": "a", "date_sel": "td:nth-child(4)",
    },
    {
        "name": "전북특별자치도교육청", "region": "전북",
        "list_url": "https://www.jbe.go.kr/board/list.jbe?boardId=BBS_0000002&menuCd=DOM_000000103001000000&contentsSid=189&cpath=&page={page}",
        "base_url": "https://www.jbe.go.kr",
        "item_selector": "table tbody tr", "title_sel": "a", "date_sel": "td:nth-child(4)",
    },
    {
        "name": "전라남도교육청", "region": "전남",
        "list_url": "https://www.jne.go.kr/main/na/ntt/selectNttList.do?mi=196&bbsId=114&pageIndex={page}",
        "base_url": "https://www.jne.go.kr",
        "item_selector": "table tbody tr", "title_sel": "a", "date_sel": "td:nth-child(4)",
    },
    {
        "name": "경상북도교육청", "region": "경북",
        "list_url": "https://www.gbe.kr/main/na/ntt/selectNttList.do?mi=3439&bbsId=1876&pageIndex={page}",
        "base_url": "https://www.gbe.kr",
        "item_selector": "table tbody tr", "title_sel": "a", "date_sel": "td:nth-child(4)",
    },
    {
        "name": "경상남도교육청", "region": "경남",
        "list_url": "https://www.gne.go.kr/user/bbs/BD_selectBbsList.do?q_rowPerPage=10&q_currPage={page}&q_bbsSn=1256",
        "base_url": "https://www.gne.go.kr",
        "item_selector": "table tbody tr", "title_sel": "a", "date_sel": "td:nth-child(5)",
    },
    {
        "name": "제주특별자치도교육청", "region": "제주",
        "list_url": "https://www.jje.go.kr/board/list.jje?boardId=BBS_0000017&menuCd=DOM_000000103001001000&contentsSid=1524&cpath=&page={page}",
        "base_url": "https://www.jje.go.kr",
        "item_selector": "table tbody tr", "title_sel": "a", "date_sel": "td:nth-child(4)",
    },
]


@dataclass
class Notice:
    region: str
    office: str
    title: str
    date: str
    url: str
    content: str = ""
    crawled_at: str = ""


def make_context(playwright):
    browser = playwright.chromium.launch(headless=True)
    context = browser.new_context(
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        locale="ko-KR",
        viewport={"width": 1280, "height": 800},
    )
    return browser, context


def get_page(context, url: str, wait: int = 3):
    page = context.new_page()
    page.goto(url, wait_until="domcontentloaded", timeout=30000)
    time.sleep(wait)
    return page


def parse_list(context, office: dict, page_num: int = 1) -> list[Notice]:
    url = office["list_url"].format(page=page_num)
    page = get_page(context, url)

    notices = []
    rows = page.query_selector_all(office["item_selector"])

    for row in rows:
        title_tag = row.query_selector(office["title_sel"])
        date_tag  = row.query_selector(office["date_sel"])

        if not title_tag:
            continue

        title = title_tag.inner_text().strip()
        if not title:
            continue

        date = date_tag.inner_text().strip() if date_tag else ""
        href = title_tag.get_attribute("href") or ""

        if href and not href.startswith("http"):
            href = office["base_url"] + "/" + href.lstrip("/")

        notices.append(Notice(
            region=office["region"],
            office=office["name"],
            title=title,
            date=date,
            url=href,
        ))

    page.close()
    return notices


def parse_detail(context, notice: Notice) -> Notice:
    if not notice.url:
        return notice
    try:
        page = get_page(context, notice.url, wait=2)
        for sel in ["div.view_content", "div.board_view", "div.cont_area",
                    "div.bbs_view", "td.content", "div.view_txt",
                    "div.detail_content", "div.bbsView", "div.ntt_view"]:
            tag = page.query_selector(sel)
            if tag:
                notice.content = tag.inner_text().strip()[:2000]
                break
        page.close()
    except Exception as e:
        log.warning(f"상세 페이지 오류: {notice.url} — {e}")

    notice.crawled_at = datetime.now().isoformat()
    return notice


def crawl_office(context, office: dict, max_pages: int = 3) -> list[Notice]:
    log.info(f"▶ {office['name']} 크롤링 시작")
    all_notices = []

    for page_num in range(1, max_pages + 1):
        notices = parse_list(context, office, page_num)
        if not notices:
            log.info(f"  └ {page_num}페이지: 항목 없음, 중단")
            break

        for n in notices:
            n = parse_detail(context, n)
            all_notices.append(n)
            time.sleep(0.5)

        log.info(f"  └ {page_num}페이지: {len(notices)}건 수집")
        time.sleep(1)

    log.info(f"  ✓ {office['name']} 완료 — 총 {len(all_notices)}건")
    return all_notices


def save(notices: list[Notice], path: str = "data/raw/notices.json"):
    Path(path).parent.mkdir(exist_ok=True, parents=True)
    data = [asdict(n) for n in notices]
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    log.info(f"💾 저장 완료: {path} ({len(data)}건)")


def main(max_pages: int = 3):
    Path("logs").mkdir(exist_ok=True)
    log.info(f"=== 17개 교육청 크롤링 시작 ({datetime.now()}) ===")
    all_notices = []

    with sync_playwright() as p:
        browser, context = make_context(p)
        for office in OFFICES:
            try:
                notices = crawl_office(context, office, max_pages=max_pages)
                all_notices.extend(notices)
            except Exception as e:
                log.error(f"{office['name']} 크롤링 오류: {e}")
            time.sleep(2)
        browser.close()

    save(all_notices)
    log.info(f"=== 전체 완료: 총 {len(all_notices)}건 ===")


if __name__ == "__main__":
    main(max_pages=3)
