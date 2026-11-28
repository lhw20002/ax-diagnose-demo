# -*- coding: utf-8 -*-
"""진단 오케스트레이션: 점수화 → 방식 추천 → 약점 추출 → 모범사례 RAG → 리포트.

AX 담당자가 '업무를 뜯어보고 → 자동화 가치 판단 → 방식 선택 → 근거 정리'하던 흐름을
하나의 재현 가능한 파이프라인으로 묶은 구조(데모).
"""
from scoring import score_task, weak_dimensions, recommend_approaches, DIMENSIONS
from report import build_context, generate_report, mock_llm


def diagnose(task, weights, retriever, llm=None):
    result = score_task(task, weights)
    approaches = recommend_approaches(task, result["dimensions"])
    weak = weak_dimensions(result["dimensions"], k=2)
    query = " ".join([
        approaches[0]["name"],
        " ".join(DIMENSIONS[w] for w in weak),
        "자연어" if task.get("nlp") else "",
        "연동" if task.get("integ") else "",
    ])
    citations = retriever.search(query, k=2)
    ctx = build_context(task, result, approaches, citations)
    report_md = generate_report(ctx, llm or mock_llm)
    return report_md, result
