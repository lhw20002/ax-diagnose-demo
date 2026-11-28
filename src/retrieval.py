# -*- coding: utf-8 -*-
"""가벼운 RAG 검색기 (TF-IDF + 코사인 유사도, 순수 표준 라이브러리).

진단에서 약한 항목을 질의로 만들어, 관련 조달 규정(가상 코퍼스)을 찾아
리포트에 근거로 인용한다. 외부 의존성·임베딩 API 없이 동작.
실제 운영에서는 이 검색기를 임베딩 기반(예: 로컬 LLM 임베딩) 벡터DB로 교체 가능.
"""
import json
import math
import re
from collections import Counter


def tokenize(text):
    return re.findall(r"[가-힣]{2,}|[a-zA-Z0-9]+", text.lower())


class Retriever:
    def __init__(self, docs):
        # docs: [{id, title, text, tags}]
        self.docs = docs
        self.toks = [
            tokenize(d["title"] + " " + d["text"] + " " + " ".join(d.get("tags", [])))
            for d in docs
        ]
        df = Counter()
        for ts in self.toks:
            for w in set(ts):
                df[w] += 1
        n = len(docs)
        self.idf = {w: math.log((n + 1) / (df[w] + 1)) + 1 for w in df}
        self.vecs = [self._vec(ts) for ts in self.toks]

    def _vec(self, toks):
        if not toks:
            return {}
        tf = Counter(toks)
        v = {w: (tf[w] / len(toks)) * self.idf.get(w, 0.0) for w in tf}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1.0
        return {w: x / norm for w, x in v.items()}

    def search(self, query, k=2):
        q = self._vec(tokenize(query))
        scored = []
        for d, v in zip(self.docs, self.vecs):
            sim = sum(q.get(w, 0.0) * x for w, x in v.items())
            scored.append((sim, d))
        scored.sort(key=lambda x: -x[0])
        return [dict(score=round(s, 3), **d) for s, d in scored[:k] if s > 0]


def load_regulations(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]
