# -*- coding: utf-8 -*-
"""업무 자동화 적합도 점수화 + 자동화 방식 추천 (가상 데이터 데모).

현업의 반복 업무가 '자동화할 가치가 있는가, 어떻게 할 것인가'를,
AX 담당자가 머리로 판단하던 과정을 항목별 규칙으로 재현 가능하게 점수화한다.
"""

# 자동화 적합도 구성 항목
DIMENSIONS = {
    "repetition": "반복성",
    "rule_clarity": "규칙 명확성",
    "structure": "입력 정형성",
    "exception": "예외 안정성",
    "roi": "ROI 잠재(절감시간)",
}


def _clamp(v):
    return max(0, min(100, round(v)))


def score_dims(t):
    return {
        "repetition": _clamp(t["freq"] / 6),          # 처리 빈도
        "rule_clarity": t["rule"],                    # 규칙 명확성
        "structure": t["struct"],                     # 입력 정형성
        "exception": 100 - t["exc"],                  # 예외 안정성(예외율 반전)
        "roi": _clamp(t["freq"] * t["mins"] / 30),    # 월 절감 잠재(빈도×시간)
    }


def score_task(t, weights):
    d = score_dims(t)
    total = round(sum(d[k] * weights[k] for k in d))
    return {"dimensions": d, "total": total}


def weak_dimensions(dim, k=2):
    return [name for name, _ in sorted(dim.items(), key=lambda kv: kv[1])[:k]]


def recommend_approaches(t, dim):
    """업무 특성에 맞는 자동화 방식을 적합도 순으로 추천(가상 데모 로직)."""
    rule, struct, rep, exc = (dim["rule_clarity"], dim["structure"],
                              dim["repetition"], dim["exception"])
    nlp, integ, judge = t.get("nlp"), t.get("integ"), t.get("judge")
    approaches = [
        {"name": "규칙 기반 RPA",
         "fit": _clamp(rule * .4 + struct * .3 + rep * .3 - (25 if nlp else 0) - (15 if judge else 0)),
         "why": "정형·규칙적 반복 입력을 화면 자동화로. 자연어·판단이 적을수록 적합."},
        {"name": "OCR + RPA",
         "fit": _clamp((100 - struct) * .4 + rule * .3 + rep * .3 - (10 if nlp else 0)),
         "why": "종이·이미지 등 비정형 입력을 OCR로 디지털화한 뒤 규칙 처리."},
        {"name": "생성형 AI(LLM)",
         "fit": _clamp((45 if nlp else 10) + (25 if judge else 5) + (100 - struct) * .2),
         "why": "자연어 이해·요약·분류·판단이 필요한 업무에. 비정형일수록 강점."},
        {"name": "규칙엔진·스크립트",
         "fit": _clamp(rule * .5 + struct * .3 + (15 if integ else 0) - (20 if nlp else 0)),
         "why": "입력·출력이 명확한 계산·변환은 가벼운 스크립트가 가장 안정적."},
        {"name": "노코드 워크플로우",
         "fit": _clamp((40 if integ else 10) + (25 if rule > 60 else 5)
                       + (15 if exc > 70 else 0) - (10 if rep > 80 else 0)),
         "why": "시스템 간 단순 트리거–액션 연결은 n8n·Zapier로 빠르게."},
    ]
    return sorted(approaches, key=lambda x: -x["fit"])
