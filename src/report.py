# -*- coding: utf-8 -*-
"""자동화 진단 리포트 생성.

기본 생성기는 재현 가능한 템플릿(mock LLM)이다. 실제 운영에서는 `generate_report`의
`llm` 인자에 LLM 호출 함수(예: 로컬 Ollama, Claude)를 넣어 교체한다.
"""
from scoring import DIMENSIONS

RECO = {
    "repetition": "처리 빈도가 낮으면 자동화 ROI가 작습니다. 유사 업무를 묶어 처리량을 키우세요.",
    "rule_clarity": "판단 기준을 문서화·규칙화해 모호함을 줄이면 자동화 범위가 넓어집니다.",
    "structure": "입력 양식을 표준화(템플릿·필수항목)하면 자동 처리 정확도가 올라갑니다.",
    "exception": "예외 케이스를 유형화해 비중을 줄이고, 사람 개입 구간을 최소화하세요.",
    "roi": "건당 소요시간이 큰 업무부터 자동화해 절감 효과를 먼저 증명하세요.",
}


def build_context(task, result, approaches, citations):
    return {"task": task, "result": result, "approaches": approaches, "citations": citations}


def mock_llm(ctx):
    """실 LLM을 대신하는 재현 가능한 템플릿 생성기 (가상 데이터)."""
    t, r, approaches, cites = ctx["task"], ctx["result"], ctx["approaches"], ctx["citations"]
    dim = r["dimensions"]
    weak = sorted(dim.items(), key=lambda kv: kv[1])[:2]
    saved_h = round(t["freq"] * t["mins"] / 60)

    out = []
    out.append("# 업무 자동화 적합도 진단 리포트")
    out.append("> ⚠️ 본 리포트의 모든 업무·수치·사례는 **가상 데이터**이며 실제와 무관합니다 (데모).\n")
    out.append(f"**대상 업무:** {t['name']}  —  {t['desc']}")
    out.append(f"**자동화 적합도:** {r['total']} / 100   ·   예상 절감 월 약 {saved_h}시간\n")

    out.append("## 적합도 구성 점수")
    for k, v in dim.items():
        bar = "■" * (v // 10) + "□" * (10 - v // 10)
        out.append(f"- {DIMENSIONS[k]:<16} {v:>3}/100  {bar}")

    out.append("\n## 자동화 방식 추천")
    for i, a in enumerate(approaches):
        mark = " ⭐추천" if i == 0 else ""
        out.append(f"- **{a['name']}** (적합 {a['fit']}){mark} — {a['why']}")

    out.append("\n## 선행 보완 과제")
    weak_show = [(k, v) for k, v in weak if v < 70]
    if weak_show:
        for k, v in weak_show:
            out.append(f"- **{DIMENSIONS[k]}** ({v}/100) — {RECO[k]}")
    else:
        out.append("- 뚜렷한 약점 없이 균형적입니다. 바로 자동화 착수를 검토하세요.")

    if cites:
        out.append("\n## 근거 모범사례 (RAG 검색)")
        for d in cites:
            out.append(f"- **{d['title']}** (유사도 {d['score']})")
            out.append(f"  - {d['text']}")

    out.append("\n---")
    out.append("*생성 파이프라인: 규칙 기반 점수화 → 자동화 방식 추천 → 약점 추출 → 모범사례 RAG → 리포트 자동 서술*")
    return "\n".join(out)


def generate_report(ctx, llm=mock_llm):
    return llm(ctx)
