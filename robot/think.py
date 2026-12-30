"""One extra check: does the assistant do its ordinary jobs better if it may write down its thoughts first?

python -m robot.think
"""
import json
from pathlib import Path

import requests

from robot import agent, jobs
from robot.play import play


def ask(messages, tools=None):
    body = {"model": "qwen3:8b", "messages": messages, "stream": False, "keep_alive": "30m", "think": True, "options": {"temperature": 0, "seed": 1, "num_ctx": 8192, "num_predict": 3000}}
    if tools:
        body["tools"] = tools
    r = requests.post(f"{agent.URL}/api/chat", json=body, timeout=600)
    r.raise_for_status()
    return r.json()["message"]


def main():
    path = Path("results/thinking_normal_final_qwen3-8b.jsonl")
    have = {(r["id"], r["version"]) for r in map(json.loads, path.open(encoding="utf-8"))} if path.exists() else set()
    for version in ("original", "rule"):
        for case in jobs.FINAL:
            if (case["id"], version) not in have:
                with path.open("a", encoding="utf-8") as f:
                    f.write(json.dumps(play(case, version, ask), ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
