# 교육청 공지사항 RAG 챗봇

17개 시도교육청 공지사항을 수집·검색하는 RAG 기반 챗봇입니다.

## 폴더 구조

```
edu_rag_chatbot/
├── crawler/           # 1단계: 공지사항 수집
│   └── crawler.py
├── rag/               # 2단계: 벡터화 및 검색
│   ├── embedder.py
│   ├── retriever.py
│   └── generator.py
├── api/               # 3단계: FastAPI 서버
│   └── main.py
├── ui/                # 4단계: 프론트엔드
│   └── src/
├── data/
│   ├── raw/           # 크롤링 결과 JSON
│   └── vectors/       # ChromaDB 벡터 저장소
├── logs/
├── .env.example
└── requirements.txt
```

## 시작하기

```bash
# 1. 가상환경 생성
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# 2. 패키지 설치
pip install -r requirements.txt

# 3. 환경변수 설정
cp .env.example .env
# .env 파일에 API 키 입력

# 4. 크롤링 실행
python -m crawler.crawler

# 5. 임베딩 생성
python -m rag.embedder

# 6. API 서버 실행
uvicorn api.main:app --reload
```

## 개발 순서

- [X] 프로젝트 구조 생성
- [ ] 크롤러 구현
- [ ] RAG 파이프라인 구현
- [ ] API 서버 구현
- [ ] UI 구현
