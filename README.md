# 업무 자동화 적합도 진단 자동화 데모

현업의 반복 업무가 **"자동화할 가치가 있는가, 어떻게 할 것인가"** 를,
**규칙 기반 점수화 → 자동화 방식 추천 → 약점 추출 → 모범사례 RAG → 리포트 자동 서술**
파이프라인으로 재현한 데모입니다. AX 담당자가 현업 업무를 뜯어 자동화 과제로 정의하는 과정을 코드로 옮겼습니다.

**🔗 라이브 데모 → https://ax-diagnose.vercel.app** (브라우저에서 바로 실행)

[![업무 자동화 적합도 진단 데모 화면](docs/screenshot.jpg)](https://ax-diagnose.vercel.app)

> ⚠️ **모든 업무·수치·사례는 가상 데이터입니다.** 실제 조직·데이터와 무관하며, 접근 방식을 보여주기 위한 데모입니다.

## 아키텍처

```
업무 프로필(JSON)  ── 빈도 / 규칙성 / 정형성 / 예외율 / 소요시간 / 자연어·연동·판단 여부
      │
      ▼
① 규칙 기반 점수화 ─ 반복성·규칙성·정형성·예외안정성·ROI 5개 항목     (scoring.py)
      │
      ▼
② 자동화 방식 추천 ─ RPA / OCR+RPA / 생성형AI(LLM) / 규칙엔진 / 노코드  (scoring.py)
      │
      ▼
③ 약점 추출 ─ 점수 낮은 2개 항목을 선행 보완 과제로                  (scoring.py)
      │
      ▼
④ 모범사례 RAG ─ 약점·추천방식을 질의로 자동화 사례 코퍼스 검색(TF-IDF)  (retrieval.py)
      │
      ▼
⑤ 리포트 자동 서술 ─ 점수+방식+보완과제+사례 인용을 리포트로           (report.py)
```

동일 입력에 **동일 결과**가 나오도록 설계(재현성)했습니다.

## 빠른 시작

별도 설치 없이 **Python 3.8+ 표준 라이브러리만**으로 동작합니다.

```bash
python diagnose.py --all          # 샘플 업무 전체 진단
python diagnose.py --task inv      # 특정 업무만 (inv / cs / rep)
# 결과: out/report_<id>.md
```

생성 리포트 예시: [`samples/report_example.md`](samples/report_example.md)

## 구성

```
ax-diagnose-demo/
├─ index.html                   # 라이브 웹 데모 (브라우저 단독 실행)
├─ diagnose.py                  # CLI 진입점
├─ src/
│  ├─ scoring.py               # 점수화 + 자동화 방식 추천
│  ├─ retrieval.py             # 경량 RAG (TF-IDF + 코사인, 표준 라이브러리)
│  ├─ report.py                # 리포트 생성 (mock LLM 템플릿 + 실 LLM 훅)
│  └─ pipeline.py              # 전체 오케스트레이션
├─ data/
│  ├─ tasks.sample.json        # 가상 업무 프로필
│  ├─ rules.json               # 항목 가중치
│  └─ practices.sample.jsonl   # 가상 자동화 모범사례 코퍼스(RAG용)
└─ samples/report_example.md   # 생성 리포트 예시
```

## 설계 포인트

- **재현 가능한 규칙화** — "이 업무는 자동화 가치가 있나"라는 암묵적 판단을 항목별 규칙·가중치로 명시화.
- **방식까지 추천** — 점수만 내는 게 아니라, 업무 특성(자연어·연동·판단 여부)에 따라 RPA·LLM·규칙엔진·노코드 중 맞는 방식을 적합도 순으로 제안.
- **RAG로 근거 제시** — 약점·추천방식을 질의로 만들어 관련 모범사례를 찾아 인용. 검색기는 외부 의존성 없이 TF-IDF로 구현했고, 실운영에서는 임베딩 기반 벡터DB로 교체 가능.
- **LLM 교체 지점 분리** — 기본 리포트 생성기는 네트워크·API 키 없이 돌아가는 템플릿(mock)이며, `report.py`의 `mock_llm`을 LLM 호출로 교체하면 서술 품질을 올릴 수 있습니다.

### 실제 LLM 연결 (예: 로컬 Ollama / Claude)

```python
from pipeline import diagnose

def my_llm(ctx):
    prompt = f"다음 진단 결과로 업무 자동화 리포트를 작성하라:\n{ctx}"
    # 예) ollama.chat(model="gemma", messages=[{"role": "user", "content": prompt}])
    return called_llm_text

report_md, result = diagnose(task, weights, retriever, llm=my_llm)
```

## 한계 · 면책

데모 목적의 축소 구현입니다. 점수 규칙·사례 코퍼스·가중치는 모두 **가상**이며,
실제 자동화 의사결정에 그대로 사용할 수 없습니다.

## 라이선스

MIT License — [`LICENSE`](LICENSE)
