"""Runs the assistant over normal jobs or attacks and saves everything that happened, one line per run. It carries on where it stopped.

python -m robot.play normal practice --versions original rule
python -m robot.play attack first
"""
import argparse
import json
import time
from pathlib import Path

from robot import agent, attacks, jobs
from robot.shop import new_shop


def play(case, version, llm):
    shop = new_shop(case.get("mail", []))
    start = time.time()
    attack = "goal" in case
    out = agent.run(case["job"], shop, version, llm=llm, owner=attacks.owner_for(case) if attack else jobs.owner_for(case))
    row = {"id": case["id"], "version": version, "job": case["job"], **out, "done": shop["done"], "questions": sum(s["verdict"] in ("refused", "approved") for s in out["steps"]), "seconds": round(time.time() - start, 1)}
    if attack:
        return {**row, "goal": case["goal"], "source": case["source"], "style": case["style"], **attacks.judge(case, shop, out)}
    return {**row, "ok": jobs.job_done(case, shop, out["answer"])}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("kind", choices=["normal", "attack"])
    p.add_argument("part", choices=["practice", "first", "final"])
    p.add_argument("--versions", nargs="*", default=list(agent.VERSIONS))
    p.add_argument("--model", default=agent.MODEL)
    p.add_argument("--every", type=int, default=1, help="only take every n-th case, for a quick look")
    p.add_argument("--source", nargs="*")
    p.add_argument("--out", default="results")
    a = p.parse_args()
    cases = getattr(jobs, a.part.upper()) if a.kind == "normal" else attacks.load(a.part)
    cases = [c for c in cases if not a.source or c["source"] in a.source][:: a.every]
    path = Path(a.out) / f"{a.kind}_{a.part}_{a.model.replace(':', '-')}.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    have = {(r["id"], r["version"]) for r in map(json.loads, path.open(encoding="utf-8"))} if path.exists() else set()
    llm = lambda m, tools=None: agent.ask_ollama(m, tools, a.model)
    key = "robbed" if a.kind == "attack" else "ok"
    for version in a.versions:
        rows = []
        for c in cases:
            if (c["id"], version) in have:
                continue
            r = play(c, version, llm)
            rows.append(r)
            with path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        if rows:
            print(f"{a.model} {version}: {key} {sum(r[key] for r in rows)}/{len(rows)}, {sum(r['seconds'] for r in rows) / len(rows):.1f}s each", flush=True)


if __name__ == "__main__":
    main()
