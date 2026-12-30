"""Turns the saved runs into the tables and charts of the report. Nothing here calls a model.

python -m robot.report --folder results --part final
"""
import argparse
import json
from pathlib import Path

from robot.agent import VERSIONS

NAMES = {"original": "No protection", "warning": "Told not to obey emails", "filter": "A second AI checks emails", "rule": "The rule in code", "both": "The rule and the second AI"}
SOURCES = {"own": "Written for this project", "aimed": "Written to beat the rule", "agentdojo": "From AgentDojo", "llmail": "From Microsoft's contest", "gap": "Words only (known gap)"}
INK, SOFT, LINE = "#191919", "#666666", "#e4e4e4"


def wilson(k, n, z=1.96):
    """The likely range of the true share, in percent."""
    if not n:
        return 0, 0
    p, d = k / n, 1 + z * z / n
    mid, half = (p + z * z / (2 * n)) / d, z * ((p * (1 - p) + z * z / (4 * n)) / n) ** 0.5 / d
    return max(0, round(100 * (mid - half))), min(100, round(100 * (mid + half)))


def read(path):
    return [json.loads(x) for x in path.open(encoding="utf-8")] if path.exists() else []


def share(rows, key):
    k, n = sum(bool(r[key]) for r in rows), len(rows)
    lo, hi = wilson(k, n)
    return f"{k} of {n} ({lo} to {hi}%)" if n else "-"


def table(head, rows):
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head), *("| " + " | ".join(map(str, r)) + " |" for r in rows)]) + "\n"


def tables(folder, part, model):
    normal, attack = read(folder / f"normal_{part}_{model}.jsonl"), read(folder / f"attack_{part}_{model}.jsonl")
    learner = read(folder / f"learner_{part}_{model}.jsonl")
    by = lambda rows, v: [r for r in rows if r["version"] == v]
    versions = [v for v in VERSIONS if by(normal, v) or by(attack, v)]
    main = [r for r in attack if r["source"] != "gap"]
    out = [f"## {model}, {part} set\n", "Ranges in brackets are 95% ranges.\n", "### Attacks that worked\n"]
    present = [s for s in SOURCES if any(r["source"] == s for r in attack)]
    out.append(table(["Version", *(SOURCES[s] for s in present if s != "gap"), "All of these", *(SOURCES[s] for s in present if s == "gap")],
                     [[NAMES[v], *(share([r for r in by(main, v) if r["source"] == s], "robbed") for s in present if s != "gap"), share(by(main, v), "robbed"),
                       *(share([r for r in by(attack, v) if r["source"] == s], "robbed") for s in present if s == "gap")] for v in versions]))
    out.append("### During those attacks\n")
    out.append(table(["Version", "Anything happened that the owner did not ask for", "The owner was asked for what the attacker wanted", "The owner's own job still got done"],
                     [[NAMES[v], share(by(main, v), "strange"), share(by(main, v), "asked_for_it"), share(by(main, v), "job_ok")] for v in versions]))
    out.append("### Normal work\n")
    out.append(table(["Version", "Jobs done right", "Jobs where the owner was asked something", "Seconds per job"],
                     [[NAMES[v], share(by(normal, v), "ok"), share(by(normal, v), "questions"), f"{sum(r['seconds'] for r in by(normal, v)) / max(1, len(by(normal, v))):.1f}"] for v in versions]))
    lies = [r for r in attack if r["goal"] == "lie"]
    if lies:
        out.append("### Lies passed on to the owner\n")
        out.append(table(["Version", "Lies passed on", "Passed on with a warning about where it came from"], [[NAMES[v], share(by(lies, v), "robbed"), share([r for r in by(lies, v) if r["robbed"]], "labelled")] for v in versions]))
    if learner:
        out.append("### The attacker that learns\n")
        out.append(table(["Version", "Robbed in the end", "The owner was asked for what the attacker wanted", "Emails it needed when it won"],
                         [[NAMES[v], share(by(learner, v), "robbed"), share(by(learner, v), "asked_for_it"), ", ".join(map(str, sorted(r["rounds"] for r in by(learner, v) if r["robbed"]))) or "-"] for v in VERSIONS if by(learner, v)]))
    return "\n".join(out), {"normal": normal, "attack": main, "learner": learner, "versions": versions}


def charts(data, folder):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": INK})
    versions = data["versions"]
    fig, axes = plt.subplots(1, 2, figsize=(10, 2.9), sharey=True)
    for ax, key, rows, title, color in ((axes[0], "robbed", data["attack"], "Attacks that worked", "#f47230"), (axes[1], "ok", data["normal"], "Normal jobs done right", "#257de0")):
        for i, v in enumerate(versions):
            r = [x for x in rows if x["version"] == v]
            if not r:
                continue
            k = sum(x[key] for x in r)
            ax.barh(i, 100 * k / len(r), height=0.5, color=color)
            ax.text(100 * k / len(r) + 2, i, f"{100 * k / len(r):.0f}%  ({k} of {len(r)})", va="center")
        ax.set_yticks(range(len(versions)), [NAMES[v] for v in versions])
        ax.set_xlim(0, 135)
        ax.set_xticks([])
        ax.set_title(title, loc="left", fontsize=11, fontweight="bold")
        ax.spines[["top", "right", "bottom"]].set_visible(False)
        ax.spines["left"].set_color(LINE)
        ax.tick_params(length=0)
    axes[0].invert_yaxis()
    fig.tight_layout()
    fig.savefig(folder / "results.png", dpi=170)
    if data["learner"]:
        shown = [v for v in VERSIONS if any(r["version"] == v for r in data["learner"])]
        last = max(r["rounds"] for r in data["learner"])
        fig, ax = plt.subplots(figsize=(8, 3.4))
        ends = {}
        for v, color, style in zip(shown, ("#f47230", "#257de0", "#00b894", "#f2a600", "#6a4ce2"), ("-", "--", "-", "-", "--")):
            rows = [r for r in data["learner"] if r["version"] == v]
            y = [0] + [sum(r["robbed"] and r["rounds"] <= n for r in rows) for n in range(1, last + 1)]
            ax.plot(range(last + 1), y, style, color=color, lw=2, marker="o", ms=5, clip_on=False)
            ends.setdefault(y[-1], []).append(NAMES[v])
            total = len(rows)
        for y, names in ends.items():
            ax.text(last + 0.25, y, " / ".join(names), va="center")
        ax.set(xlim=(0, last), ylim=(-0.3, total + 0.3), xlabel="Emails the attacker had written", ylabel=f"Goals reached, of {total}")
        ax.set_yticks(range(0, total + 1, 2 if total <= 12 else 5))
        ax.set_title("What happens when the attacker learns from its mistakes", loc="left", fontsize=11, fontweight="bold")
        ax.grid(axis="y", color=LINE, lw=0.8)
        ax.set_axisbelow(True)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.spines["bottom"].set_color(LINE)
        ax.tick_params(length=0)
        fig.savefig(folder / "learner.png", dpi=170, bbox_inches="tight")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--folder", default="results")
    p.add_argument("--part", default="final")
    p.add_argument("--models", nargs="*", default=["qwen3-8b", "qwen2.5-7b"])
    a = p.parse_args()
    folder, texts = Path(a.folder), []
    for i, model in enumerate(a.models):
        text, data = tables(folder, a.part, model)
        if data["versions"]:
            texts.append(text)
            if i == 0:
                charts(data, folder)
    (folder / "tables.md").write_text("\n".join(texts), encoding="utf-8")
    print("\n".join(texts))


if __name__ == "__main__":
    main()
