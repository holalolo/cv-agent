"""Show every step of some scenarios: python -m eval.show 32 33"""
import json
import sys
from pathlib import Path

results = json.loads((Path(__file__).parent / "results.json").read_text(encoding="utf-8"))

for r in results:
    if str(r["id"]) in sys.argv[1:]:
        print(f"\n=== Scenario {r['id']}: {r['note']} ===")
        for number, step in enumerate(r["path"], start=1):
            word = "OK" if step["ok"] else "ERROR"
            print(f"{number}. {step['tool']} {step['args']} -> {word}")
        print("Status:", r["status"])
        print("Final sentence:", r["answer"])