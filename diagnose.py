#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""공공조달 진입 적합도 진단 자동화 데모 (가상 데이터).

사용법:
    python diagnose.py --all               # 샘플 기업 전체 진단
    python diagnose.py --company mir        # 특정 기업만
    python diagnose.py --company hae --out out

※ 모든 입력 데이터(기업·규정·점수)는 가상이며 실제와 무관합니다.
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "src"))

from retrieval import load_regulations, Retriever  # noqa: E402
from pipeline import diagnose  # noqa: E402

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def _load_json(rel):
    with open(os.path.join(HERE, rel), encoding="utf-8") as f:
        return json.load(f)


def main():
    ap = argparse.ArgumentParser(
        description="공공조달 진입 적합도 진단 자동화 데모 (가상 데이터)"
    )
    ap.add_argument("--company", help="진단할 기업 id (data/companies.sample.json)")
    ap.add_argument("--all", action="store_true", help="샘플 기업 전체 진단")
    ap.add_argument("--out", default="out", help="리포트 저장 폴더")
    args = ap.parse_args()

    companies = _load_json("data/companies.sample.json")
    rules = _load_json("data/rules.json")
    regs = load_regulations(os.path.join(HERE, "data/regulations.sample.jsonl"))
    retriever = Retriever(regs)

    if args.all:
        targets = companies
    elif args.company:
        targets = [c for c in companies if c["id"] == args.company]
        if not targets:
            print(f"[오류] id '{args.company}' 없음. 가능한 id: "
                  + ", ".join(c["id"] for c in companies))
            return 1
    else:
        targets = companies[:1]

    out_dir = os.path.join(HERE, args.out)
    os.makedirs(out_dir, exist_ok=True)
    for c in targets:
        report_md, result = diagnose(c, rules["weights"], retriever)
        path = os.path.join(out_dir, f"report_{c['id']}.md")
        with open(path, "w", encoding="utf-8") as f:
            f.write(report_md)
        print(f"[{c['name']}] 종합 적합도 {result['total']}/100  →  {os.path.relpath(path, HERE)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
