# -*- coding: utf-8 -*-
"""규칙 기반 공공조달 진입 적합도 점수화 엔진 (가상 데이터 데모).

수작업 컨설턴트가 머리로 판단하던 '이 기업이 공공조달에 들어갈 준비가 됐나'를
항목별 규칙으로 재현 가능하게 점수화한다. 동일 입력 → 동일 결과(재현성).
"""

# 진단 항목 정의 (표시명)
DIMENSIONS = {
    "certification": "인증 보유",
    "track_record": "조달 실적",
    "price": "가격 경쟁력",
    "agency_fit": "수요기관 적합성",
    "contract": "계약유형 적합(MAS)",
}


def score_certification(c):
    s = 20
    if c.get("has_gs_cert"):
        s += 45
    if c.get("innovation_product"):
        s += 25
    s += 10 * len(c.get("certs", []))
    return min(s, 100)


def score_track_record(c):
    n = c.get("procurement_records", 0)
    return min(100, 20 + n * 20)


def score_price(c):
    # price_index: 1.0 = 시장 평균, 낮을수록 경쟁력. 0.85~1.15 범위를 0~100으로 환산.
    idx = c.get("price_index", 1.0)
    return max(0, min(100, round((1.15 - idx) / 0.30 * 100)))


def score_agency_fit(c):
    return min(100, 30 + 20 * len(c.get("target_agencies", [])))


def score_contract(c):
    return 80 if c.get("mas_eligible") else 35


SCORERS = {
    "certification": score_certification,
    "track_record": score_track_record,
    "price": score_price,
    "agency_fit": score_agency_fit,
    "contract": score_contract,
}


def score_company(company, weights):
    """항목별 점수 + 가중 종합 점수를 반환."""
    dim = {k: SCORERS[k](company) for k in SCORERS}
    total = round(sum(dim[k] * weights[k] for k in dim))
    return {"dimensions": dim, "total": total}


def weak_dimensions(dim, k=2):
    """점수가 낮은 상위 k개 항목명을 반환(보완 과제 선정용)."""
    return [name for name, _ in sorted(dim.items(), key=lambda kv: kv[1])[:k]]
