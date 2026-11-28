# -*- coding: utf-8 -*-
"""진단 오케스트레이션: 점수화 → 약점 추출 → 규정 RAG → 리포트 생성.

수작업 컨설턴트가 '자료 보고 → 판단 → 규정 찾고 → 리포트 쓰기'로 5일 걸리던 흐름을
하나의 재현 가능한 파이프라인으로 묶은 구조(데모).
"""
from scoring import score_company, weak_dimensions, DIMENSIONS
from report import build_context, generate_report, mock_llm


def diagnose(company, weights, retriever, llm=None):
    result = score_company(company, weights)
    weak = weak_dimensions(result["dimensions"], k=2)
    # 약한 항목 + 제품명을 질의로 만들어 관련 규정 검색
    query = " ".join(DIMENSIONS[w] for w in weak) + " " + company.get("product", "")
    citations = retriever.search(query, k=2)
    ctx = build_context(company, result, citations)
    report_md = generate_report(ctx, llm or mock_llm)
    return report_md, result
