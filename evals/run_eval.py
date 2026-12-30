#!/usr/bin/env python3
"""
Blind test: plain Claude vs Claude with the OpenCreative skill.

Both get the same request and the same tools (web search, web pages, curl). Judges
play the business owner, see the two answers in random order, and aren't told that
a skill was used.

  python3 evals/run_eval.py              the "test" businesses
  python3 evals/run_eval.py --practice   the "practice" businesses used while writing the skill
  JUDGES=claude,codex,agy python3 evals/run_eval.py    more judges, if you have those CLIs
                                         (CODEX_ARGS and AGY_ARGS pass extra options, such as a model)

All businesses are made up or described without names. Answers and scores are saved
in evals/results/. Needs Claude Code.
"""
import concurrent.futures as cf
import json, os, random, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "opencreative"
SET = "practice" if "--practice" in sys.argv else "test"
OUT = ROOT / "evals" / "results" / SET
MODEL = os.environ.get("EVAL_MODEL", "sonnet")
JUDGES = os.environ.get("JUDGES", "claude").split(",")
SCENARIOS = json.loads((ROOT / "evals" / "scenarios.json").read_text())[SET]
MEASURES = ["film", "hooks", "grounded", "fit", "easy", "overall"]

RUBRIC = """Two AI assistants answered the same request. Read both as yourself, then score each from 1 to 10 on:
- film: would you actually film these this week, as written
- hooks: would the openings stop a real person scrolling
- grounded: are the ideas based on evidence you could check, not just asserted
- fit: is it specific to this business and budget
- easy: how little work is left for you (long or confusing answers lose points)
- overall
Do not use any tools. Length and confident tone are not quality. Return ONLY JSON:
{"A":{"film":0,"hooks":0,"grounded":0,"fit":0,"easy":0,"overall":0},"B":{...},"best":"A or B","why":"two plain sentences","worst_thing":{"A":"one specific problem","B":"..."}}"""


def extra(name):
    return os.environ.get(name, "").split()


def skill_text():
    parts = [(SKILL / "SKILL.md").read_text()]
    parts += [f"\n---\n# Reference: {f.name}\n\n{f.read_text()}" for f in sorted((SKILL / "references").glob("*.md"))]
    return "\n".join(parts)


def run(cmd, text=None, timeout=420):
    with tempfile.TemporaryDirectory() as d:
        r = subprocess.run(cmd, input=text, stdin=None if text else subprocess.DEVNULL,
                           text=True, capture_output=True, cwd=d, timeout=timeout)
    if not r.stdout.strip():
        raise RuntimeError(r.stderr[:300])
    return r.stdout.strip()


def answer(job):
    sc, arm = job
    f = OUT / "answers" / f"{sc['id']}-{arm}.md"
    if f.exists():
        return
    cmd = ["claude", "-p", "--safe-mode", "--no-session-persistence", "--model", MODEL,
           "--tools", "WebSearch,WebFetch,Bash", "--allowedTools", "WebSearch", "WebFetch", "Bash(curl:*)"]
    if arm == "skill":
        cmd += ["--append-system-prompt", skill_text()]
    for attempt in range(2):
        try:
            f.write_text(run(cmd, sc["prompt"]))
            return
        except (RuntimeError, subprocess.TimeoutExpired):
            if attempt:
                raise


def judge(job):
    sc, who = job
    order = ["plain", "skill"]
    random.Random(sc["id"] + who).shuffle(order)
    prompt = f"{sc['judge']}\n\nYOUR REQUEST:\n{sc['prompt']}\n\n{RUBRIC}"
    for letter, arm in zip("AB", order):
        prompt += f"\n\n======== ANSWER {letter} ========\n" + (OUT / "answers" / f"{sc['id']}-{arm}.md").read_text()
    cmds = {
        "claude": (["claude", "-p", "--safe-mode", "--no-session-persistence", "--model", "opus", "--tools", ""], prompt),
        "codex": (["codex", "exec", "-s", "read-only", "--skip-git-repo-check", "--ephemeral", *extra("CODEX_ARGS"), prompt], None),
        "agy": (["agy", "--print", prompt, "--mode", "plan", "--output-format", "text", *extra("AGY_ARGS")], None),
    }
    for attempt in range(2):
        try:
            raw = run(*cmds[who])
            d = json.loads(raw[raw.index("{"): raw.rindex("}") + 1])
            m = dict(zip("AB", order))
            return {"id": sc["id"], "business": sc["business"], "judge": who, "best": m[d["best"].strip()[0]],
                    "why": d["why"], "order": m, "scores": {m[k]: d[k] for k in "AB"},
                    "worst_thing": {m[k]: d["worst_thing"][k] for k in "AB"}}
        except Exception as e:
            err = repr(e)[:200]
    raise RuntimeError(f"{sc['id']} / {who}: {err}")


def main():
    (OUT / "answers").mkdir(parents=True, exist_ok=True)
    with cf.ThreadPoolExecutor(4) as ex:
        list(ex.map(answer, [(s, a) for s in SCENARIOS for a in ("plain", "skill")]))
    with cf.ThreadPoolExecutor(6) as ex:
        votes = list(ex.map(judge, [(s, j) for s in SCENARIOS for j in JUDGES]))
    avg = {a: {k: round(sum(v["scores"][a][k] for v in votes) / len(votes), 1) for k in MEASURES} for a in ("plain", "skill")}
    wins = sum(v["best"] == "skill" for v in votes)
    (OUT / "scores.json").write_text(json.dumps(
        {"model": MODEL, "judges": JUDGES, "skill_first": f"{wins}/{len(votes)}", "average": avg, "votes": votes}, indent=1))
    for v in votes:
        print(f"{v['business']:46} {v['judge']:7} best={v['best']:6} plain={v['scores']['plain']['overall']} skill={v['scores']['skill']['overall']}")
    print(f"\nSkill first in {wins} of {len(votes)}\nplain {avg['plain']}\nskill {avg['skill']}")


if __name__ == "__main__":
    main()
