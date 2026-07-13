from playwright.sync_api import sync_playwright
import time

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        locale="ko-KR",
        viewport={"width": 1280, "height": 800},
    )
    page = context.new_page()
    
    url = "https://www.sen.go.kr/user/bbs/BD_selectBbsList.do?q_rowPerPage=10&q_currPage=1&q_sortName=&q_sortOrder=&q_searchKeyTy2=1005&q_searchStartDt=&q_searchEndDt=&q_bbsSn=1100&q_bbsDocNo=&q_clsfNo=&q_searchKeyTy=ttl___1002&q_searchVal="
    page.goto(url, wait_until="domcontentloaded", timeout=30000)
    time.sleep(5)
    
    # 다양한 선택자 시도
    for sel in ["table tbody tr", "tbody tr", "tr", "ul li", ".board_list li"]:
        els = page.query_selector_all(sel)
        if els:
            print(f"✅ {sel}: {len(els)}개")
            if sel in ["table tbody tr", "tbody tr", "tr"]:
                first = els[0]
                a = first.query_selector("a")
                if a:
                    print(f"   첫번째 링크: {a.inner_text().strip()[:50]} | {a.get_attribute('href')}")
    
    browser.close()
