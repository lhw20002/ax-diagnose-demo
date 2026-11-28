# 로컬 LLM 실측 벤치마크

고객 문의 **분류 + 1차 답변 초안** 작업을 로컬 모델로 실제 돌려
**건당 시간 · 토큰 · 분류 정확도**를 실측합니다. 이 결과(`bench_results.json`)로
"AI가 실제로 이만큼 빠르고, 비용을 이만큼 줄인다"는 Before/After·ROI 데모를 만듭니다.

> 입력 문의 15건은 가상 예시지만, **측정되는 성능 수치(시간·토큰·정확도)는 실측값**입니다.

## 실행 (GPU PC에서)

표준 라이브러리만 쓰므로 설치할 패키지가 없습니다. Python 3.8+ 만 있으면 됩니다.

**1) 로컬 모델 서버를 켭니다.**
- Ollama: `ollama serve` 가 떠 있고 모델이 받아져 있어야 합니다 (`ollama pull gemma2:9b` 등)
- LM Studio / llama.cpp / vLLM: OpenAI 호환 서버를 켜 둡니다

**2) 이 폴더에서 실행합니다.**
```bash
# Ollama (기본)
python bench.py --model gemma2:9b
python bench.py --model qwen2.5:7b

# OpenAI 호환 서버(LM Studio 등)
python bench.py --api openai --url http://localhost:1234/v1 --model <모델명>
```

**3) 생성된 `bench_results.json` 을 돌려주세요.**  → 그걸로 데모를 짓습니다.

## 옵션
- `--model`   (필수) 로컬 모델 이름
- `--api`     `ollama`(기본) 또는 `openai`
- `--url`     서버 URL (ollama 기본 `http://localhost:11434`)
- `--timeout` 건당 타임아웃 초 (기본 180)

## 무엇을 측정하나
- **건당 처리 시간**(초) · **토큰 수**(프롬프트/생성) · **분류 정확도**(라벨 대비)
- 요약: 평균 시간, 전체 소요, 평균 토큰, 정확도, 모델명, 실행 시각

여러 모델을 비교하고 싶으면 `--model` 만 바꿔 여러 번 돌려 각 `bench_results.json` 을 주세요
(예: `--out gemma.json`, `--out qwen.json`).
