"""
generator.py
RAG 답변 생성 - 표 데이터 + 텍스트 답변 동시 생성
"""

import os
import json
import logging
from dotenv import load_dotenv
from anthropic import Anthropic
from rag.retriever import retrieve

load_dotenv()

log = logging.getLogger(__name__)
client = Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

SYSTEM_PROMPT = """당신은 전국 17개 교육청 공지사항을 분석하는 AI 어시스턴트입니다.

응답은 반드시 다음 JSON 형식으로만 답하세요. 마크다운 코드 블록 없이 순수 JSON만:

{
  "summary": "전체 요약 (2-3문장)",
  "table": {
    "columns": ["교육청", "제목", "주요내용", "날짜"],
    "rows": [
      ["서울", "공지제목", "핵심내용 요약", "2024-01-01"],
      ...
    ]
  },
  "insights": [
    "주요 인사이트 1",
    "주요 인사이트 2"
  ],
  "sources": [0, 1, 2]
}

규칙:
1. table.columns는 질문에 맞게 동적으로 구성 (예: 예산 질문이면 "예산규모" 컬럼 추가)
2. table.rows는 제공된 공지 데이터만 사용. 정보가 없으면 "정보없음"
3. insights는 데이터에서 발견한 패턴이나 핵심 (3-5개)
4. sources는 참고한 공지의 인덱스 번호 배열
5. 관련 공지가 없으면 summary에 명시하고 table.rows는 빈 배열
6. 모든 텍스트는 한국어로
"""


def build_context(notices: list[dict]) -> str:
    if not notices:
        return "관련 공지사항을 찾을 수 없습니다."
    lines = []
    for i, n in enumerate(notices):
        lines.append(f"[{i}] 교육청: {n['office']} ({n['region']}) | 제목: {n['title']} | 날짜: {n['date']} | 내용: {n['content_snippet']} | URL: {n['url']}")
    return "\n".join(lines)


def ask(query, region=None, n_results=10):
    notices = retrieve(query, n_results=n_results, region=region)
    context = build_context(notices)
    user_message = f"공지사항 데이터:\n{context}\n\n질문: {query}\n\n위 데이터를 분석해서 JSON 형식으로 답변하세요."

    response = client.messages.create(
        model="claude-opus-4-5",
        max_tokens=2500,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_message}]
    )

    answer_text = response.content[0].text.strip()

    # 마크다운 코드 블록 제거 (혹시 포함된 경우)
    if answer_text.startswith("```"):
        answer_text = answer_text.split("```")[1]
        if answer_text.startswith("json"):
            answer_text = answer_text[4:]
        answer_text = answer_text.strip()

    # JSON 파싱 시도
    try:
        structured = json.loads(answer_text)
    except json.JSONDecodeError:
        # 파싱 실패하면 텍스트 그대로 반환
        structured = {
            "summary": answer_text,
            "table": {"columns": [], "rows": []},
            "insights": [],
            "sources": []
        }

    return {
        "query": query,
        "structured": structured,
        "sources": notices,
    }


if __name__ == "__main__":
    result = ask("디지털 선도학교 예산 관련 공지를 표로 정리해줘")
    print(json.dumps(result["structured"], ensure_ascii=False, indent=2))
