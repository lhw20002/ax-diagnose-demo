# -*- coding: utf-8 -*-
"""진단 리포트 생성.

기본 생성기는 재현 가능한 템플릿(mock LLM)이다. 실제 운영에서는 `generate_report`의
`llm` 인자에 LLM 호출 함수(예: 로컬 Ollama Gemma, Claude API)를 넣어 교체한다.
데모가 네트워크·API 키 없이 동작하도록 기본값은 템플릿으로 둔다.
"""
from scoring import DIMENSIONS

# 항목별 보완 권고 문구 (가상 데모)
RECO = {
    "certification": "GS인증·성능인증 등 기술인증을 확보해 우수조달물품 지정 요건을 갖추세요.",
    "track_record": "소액 수의계약·시범구매로 초기 납품 실적을 쌓아 신뢰도를 올리세요.",
    "price": "원가 구조를 점검해 조달 등록가 경쟁력을 확보하세요.",
    "agency_fit": "수요가 큰 수요기관군으로 타깃을 좁혀 마케팅하세요.",
    "contract": "다수공급자계약(MAS) 품목 요건을 검토해 2단계 경쟁 진입을 준비하세요.",
}


def build_context(company, result, citations):
    return {"company": company, "result": result, "citations": citations}


def mock_llm(ctx):
    """실 LLM을 대신하는 재현 가능한 템플릿 생성기 (가상 데이터)."""
    c, r, cites = ctx["company"], ctx["result"], ctx["citations"]
    dim = r["dimensions"]
    weak = sorted(dim.items(), key=lambda kv: kv[1])[:2]

    out = []
    out.append("# 공공조달 진입 적합도 진단 리포트")
    out.append("> ⚠️ 본 리포트의 모든 회사·수치·규정은 **가상 데이터**이며 실제와 무관합니다 (데모).\n")
    out.append(f"**대상:** {c['name']}  ·  제품: {c['product']}")
    out.append(f"**종합 적합도:** {r['total']} / 100\n")

    out.append("## 항목별 점수")
    for k, v in dim.items():
        bar = "■" * (v // 10) + "□" * (10 - v // 10)
        out.append(f"- {DIMENSIONS[k]:<16} {v:>3}/100  {bar}")

    out.append("\n## 우선 보완 과제")
    for k, v in weak:
        out.append(f"- **{DIMENSIONS[k]}** ({v}/100) — {RECO[k]}")

    if cites:
        out.append("\n## 근거 규정 (RAG 검색 결과)")
        for d in cites:
            out.append(f"- **{d['title']}** (유사도 {d['score']})")
            out.append(f"  - {d['text']}")

    out.append("\n---")
    out.append("*생성 파이프라인: 규칙 기반 점수화 → 약점 항목 추출 → 규정 RAG 검색 → 리포트 자동 서술*")
    return "\n".join(out)


def generate_report(ctx, llm=mock_llm):
    return llm(ctx)
