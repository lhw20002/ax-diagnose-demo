#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""로컬 LLM 실측 벤치마크 러너 — 고객 문의 분류 + 1차 답변 초안.

GPU PC에서 로컬 모델로 한 번 돌려 '건당 시간·토큰·정확도'를 실측하고
bench_results.json으로 저장합니다. 이 결과로 Before/After·비용절감 데모를 만듭니다.

표준 라이브러리만 사용(설치 불필요). Ollama와 OpenAI 호환 서버(LM Studio/llama.cpp/vLLM) 둘 다 지원.

사용 예:
  # Ollama (기본)
  python bench.py --model gemma2:9b
  python bench.py --model qwen2.5:7b --url http://localhost:11434

  # OpenAI 호환 (LM Studio 등)
  python bench.py --api openai --url http://localhost:1234/v1 --model <모델명>

결과: bench_results.json  →  이 파일을 돌려주세요.
"""
import argparse
import json
import sys
import time
import urllib.request
import urllib.error
from datetime import datetime

CATEGORIES = ["배송", "결제", "환불", "계정", "기타"]
SYSTEM = (
    "너는 전자상거래 고객지원 분류·답변 어시스턴트다. 입력된 고객 문의를 읽고 JSON만 출력하라. "
    '형식: {"category": "배송|결제|환불|계정|기타 중 하나", "reply": "2~3문장의 정중한 한국어 1차 답변 초안"} '
    "category는 반드시 다섯 중 하나의 단어만 쓴다."
)


def _post(url, payload, timeout):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    t0 = time.perf_counter()
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read().decode("utf-8")
    dt = time.perf_counter() - t0
    return json.loads(raw), dt


def call_ollama(base, model, text, timeout):
    body = {
        "model": model,
        "messages": [{"role": "system", "content": SYSTEM},
                     {"role": "user", "content": text}],
        "stream": False, "format": "json", "options": {"temperature": 0},
    }
    d, dt = _post(base.rstrip("/") + "/api/chat", body, timeout)
    content = d.get("message", {}).get("content", "")
    return content, dt, d.get("prompt_eval_count"), d.get("eval_count")


def call_openai(base, model, text, timeout):
    body = {
        "model": model,
        "messages": [{"role": "system", "content": SYSTEM},
                     {"role": "user", "content": text}],
        "temperature": 0,
        "response_format": {"type": "json_object"},
    }
    d, dt = _post(base.rstrip("/") + "/chat/completions", body, timeout)
    content = d["choices"][0]["message"]["content"]
    usage = d.get("usage", {})
    return content, dt, usage.get("prompt_tokens"), usage.get("completion_tokens")


def parse_out(content):
    """모델 출력에서 category/reply 추출(견고하게)."""
    cat, reply = None, ""
    try:
        o = json.loads(content)
        cat = (o.get("category") or "").strip()
        reply = (o.get("reply") or "").strip()
    except Exception:
        # JSON이 아니면 카테고리 단어만이라도 탐색
        for c in CATEGORIES:
            if c in content:
                cat = c
                break
        reply = content.strip()
    if cat not in CATEGORIES:
        cat = next((c for c in CATEGORIES if cat and c in cat), None)
    return cat, reply


def main():
    ap = argparse.ArgumentParser(description="로컬 LLM 실측 벤치마크 (고객 문의 분류·답변)")
    ap.add_argument("--model", required=True, help="로컬 모델 이름 (예: gemma2:9b, qwen2.5:7b)")
    ap.add_argument("--api", choices=["ollama", "openai"], default="ollama")
    ap.add_argument("--url", default=None, help="서버 URL (ollama 기본 http://localhost:11434, openai 기본 http://localhost:1234/v1)")
    ap.add_argument("--timeout", type=int, default=180)
    ap.add_argument("--data", default="tickets.sample.json")
    ap.add_argument("--out", default="bench_results.json")
    a = ap.parse_args()

    base = a.url or ("http://localhost:11434" if a.api == "ollama" else "http://localhost:1234/v1")
    caller = call_ollama if a.api == "ollama" else call_openai

    with open(a.data, encoding="utf-8") as f:
        tickets = json.load(f)

    print(f"▶ 모델={a.model}  api={a.api}  url={base}  문의 {len(tickets)}건\n")
    items, correct, lat_total, ptok_total, ctok_total = [], 0, 0.0, 0, 0
    for i, t in enumerate(tickets, 1):
        try:
            content, dt, ptok, ctok = caller(base, a.model, t["text"], a.timeout)
        except urllib.error.URLError as e:
            print(f"[오류] 서버 연결 실패: {e}\n서버가 떠 있는지, --url/--model 이 맞는지 확인하세요.")
            return 1
        except Exception as e:
            print(f"[{i}] 호출 실패: {e}")
            continue
        cat, reply = parse_out(content)
        ok = (cat == t["label"])
        correct += 1 if ok else 0
        lat_total += dt
        ptok_total += ptok or 0
        ctok_total += ctok or 0
        items.append({"id": t["id"], "text": t["text"], "label": t["label"],
                      "predicted": cat, "correct": ok, "reply": reply,
                      "latency_s": round(dt, 2),
                      "prompt_tokens": ptok, "completion_tokens": ctok})
        print(f"[{i:2d}/{len(tickets)}] {dt:5.1f}s  정답={t['label']:<2}  예측={str(cat):<2}  {'✓' if ok else '✗'}")

    n = len(items)
    if n == 0:
        print("처리된 항목이 없습니다.")
        return 1
    summary = {
        "model": a.model, "api": a.api,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "n": n,
        "accuracy": round(correct / n, 3),
        "avg_latency_s": round(lat_total / n, 2),
        "total_latency_s": round(lat_total, 1),
        "avg_tokens": round((ptok_total + ctok_total) / n, 1) if (ptok_total + ctok_total) else None,
        "total_prompt_tokens": ptok_total or None,
        "total_completion_tokens": ctok_total or None,
    }
    out = {"summary": summary, "items": items}
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)

    print("\n─ 실측 요약 ─────────────────────────")
    print(f"  모델        {a.model}")
    print(f"  건수        {n}건")
    print(f"  분류 정확도   {summary['accuracy']*100:.1f}%")
    print(f"  건당 평균     {summary['avg_latency_s']}초")
    print(f"  전체 소요     {summary['total_latency_s']}초")
    if summary["avg_tokens"]:
        print(f"  건당 토큰     {summary['avg_tokens']}")
    print(f"\n저장: {a.out}  ← 이 파일을 돌려주세요.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
