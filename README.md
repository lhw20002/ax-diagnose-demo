# 공공조달 진입 적합도 진단 자동화 데모

사람이 머리로 하던 **"이 기업이 공공조달에 들어갈 준비가 됐나"** 진단을,
**규칙 기반 점수화 → 약점 추출 → 규정 RAG 검색 → 리포트 자동 서술** 파이프라인으로 재현한 데모입니다.

**🔗 라이브 데모 → https://ax-diagnose.vercel.app** (브라우저에서 바로 실행)

> ⚠️ **모든 기업·수치·규정은 가상 데이터입니다.** 실제 회사나 실제 조달 규정과 무관하며, 접근 방식을 보여주기 위한 데모입니다.

## 배경

실제로 공공조달 진입지원 서비스를 기획·구축하며, 컨설턴트가 기업 1곳을 진단하는 데
**자료 수집 → 경쟁사·시장 비교 → 규정 확인 → 리포트 작성**으로 평균 **약 5일**이 걸리던 흐름을
재현 가능한 파이프라인으로 바꿨습니다. 이 레포는 그 **접근 방식**을, 민감정보를 제거하고
**가상 데이터로 재구성**한 공개용 데모입니다. (실서비스 코드·데이터는 포함하지 않습니다.)

## 아키텍처

```
기업 프로필(JSON)
      │
      ▼
① 규칙 기반 점수화 ─ 인증/실적/가격/수요기관/계약유형 5개 항목  (scoring.py)
      │
      ▼
② 약점 항목 추출 ─ 점수 낮은 2개 항목을 보완 과제로              (scoring.py)
      │
      ▼
③ 규정 RAG 검색 ─ 약점 키워드로 조달 규정 코퍼스 검색(TF-IDF)   (retrieval.py)
      │
      ▼
④ 리포트 자동 서술 ─ 점수+보완과제+규정 인용을 리포트로          (report.py)
      │
      ▼
   진단 리포트(Markdown)
```

동일 입력에 **동일 결과**가 나오도록 설계(재현성)했습니다.

## 빠른 시작

별도 설치 없이 **Python 3.8+ 표준 라이브러리만**으로 동작합니다.

```bash
python diagnose.py --all            # 샘플 기업 전체 진단
python diagnose.py --company mir     # 특정 기업만
# 결과: out/report_<id>.md
```

생성 리포트 예시: [`samples/report_example.md`](samples/report_example.md)

## 구성

```
ax-diagnose-demo/
├─ diagnose.py                  # CLI 진입점
├─ src/
│  ├─ scoring.py               # 규칙 기반 점수화 엔진
│  ├─ retrieval.py             # 경량 RAG (TF-IDF + 코사인, 표준 라이브러리)
│  ├─ report.py                # 리포트 생성 (mock LLM 템플릿 + 실 LLM 훅)
│  └─ pipeline.py              # 점수화→RAG→리포트 오케스트레이션
├─ data/
│  ├─ companies.sample.json    # 가상 기업 프로필
│  ├─ rules.json               # 항목 가중치
│  └─ regulations.sample.jsonl # 가상 조달 규정 코퍼스(RAG용)
└─ samples/report_example.md   # 생성 리포트 예시
```

## 설계 포인트

- **재현 가능한 규칙화** — 컨설턴트의 암묵적 판단을 항목별 규칙·가중치로 명시화. 같은 입력이면 같은 점수.
- **RAG로 근거 제시** — 약점 항목을 질의로 만들어 관련 규정을 찾아 리포트에 인용. 검색기는 외부 의존성 없이 TF-IDF로 구현했고, 실운영에서는 **임베딩 기반 벡터DB로 교체 가능**합니다.
- **LLM 교체 지점을 분리** — 기본 리포트 생성기는 네트워크·API 키 없이 돌아가는 템플릿(mock)입니다. 실제 서술 품질이 필요하면 아래처럼 **LLM 호출로 교체**합니다.

### 실제 LLM 연결 (예: 로컬 Ollama / Claude)

```python
from pipeline import diagnose

def my_llm(ctx):
    prompt = f"다음 진단 결과로 공공조달 진입 리포트를 작성하라:\n{ctx}"
    # 예) ollama.chat(model="gemma", messages=[{"role":"user","content":prompt}])
    # 예) anthropic 클라이언트로 Claude 호출
    return called_llm_text

report_md, result = diagnose(company, weights, retriever, llm=my_llm)
```

`report.py`의 `mock_llm`을 그대로 대체하는 형태라, 파이프라인은 수정 없이 동작합니다.

## 이 데모가 보여주는 것

- 현업 업무를 **진단 → 규칙화 → 자동화 과제로 정의**하는 접근
- **생성형 AI·RAG**를 업무 산출물(진단 리포트)에 실제로 끼워 넣는 구조
- **ROI 관점**(수작업 5일 → 자동 파이프라인)으로 묶어 설명하는 방식

## 한계 · 면책

데모 목적의 축소 구현입니다. 점수 규칙·규정 코퍼스·가중치는 모두 **가상**이며,
실제 조달 적합도 판단이나 법적 판단에 사용할 수 없습니다.

## 라이선스

MIT License — [`LICENSE`](LICENSE)
