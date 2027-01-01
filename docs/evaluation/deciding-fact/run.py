#!/usr/bin/env python3
"""Run the scenarios, score them blind and summarize. Standard library only.

run.py answers --arm v1.2.1 --ref 2aa8162 --split dev
run.py judge   --batch dev --arms v1.2.1
run.py summary --batch dev
"""
import argparse
import concurrent.futures as cf
import json
import os
import random
import re
import statistics
import subprocess
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PAYLOAD = ["SKILL.md", "LICENSE", "VERSION", "references", "logic", "agents"]
MODELS = ["claude-opus-5-6", "claude-haiku-5-5"]
JUDGES = ["gpt-6.1-sol", "claude-sonnet-5-6"]
SCENARIOS = json.loads((HERE / "scenarios.json").read_text())
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")


def clean_env():
    """Hide the parent agent session; subscription sign-in comes from HOME."""
    return {"HOME": os.environ["HOME"], "PATH": os.environ["PATH"], "LANG": "C.UTF-8"}


def claude(prompt, model, cwd, tools):
    cmd = ["claude", "-p", "--model", model, "--setting-sources", "project",
           "--strict-mcp-config", "--tools", tools, "--output-format", "stream-json",
           "--verbose", "--no-session-persistence"]
    out = subprocess.run(cmd, input=prompt, cwd=cwd, env=clean_env(), text=True,
                         capture_output=True, timeout=900)
    return [json.loads(line) for line in out.stdout.splitlines() if line.startswith("{")]


def scrub(text, cwd):
    return EMAIL.sub("<email>", text.replace(str(cwd), ".").replace(os.environ["HOME"], "~"))


def answer(scenario, arm, ref, model, repeat):
    with tempfile.TemporaryDirectory(prefix="tt-eval-") as tmp:
        skill = Path(tmp, ".claude/skills/thinking-toolkit")
        skill.mkdir(parents=True)
        tar = subprocess.run(["git", "-C", str(ROOT), "archive", ref, *PAYLOAD],
                             check=True, capture_output=True).stdout
        subprocess.run(["tar", "x", "-C", str(skill)], input=tar, check=True)
        for name, body in scenario["files"].items():
            path = Path(tmp, name)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(body)
        for attempt in (1, 2):
            start = time.time()
            events = claude(scenario["prompt"], model, tmp, "Read,Glob,Grep,Skill")
            result = next((e for e in events if e["type"] == "result"), {})
            if result.get("subtype") == "success" and not result.get("is_error"):
                break
        else:
            raise RuntimeError(f"{scenario['id']} {model} {repeat}: {str(result)[:400]}")
        calls = [[b["name"], scrub(json.dumps(b["input"]), tmp)]
                 for e in events if e["type"] == "assistant"
                 for b in e["message"]["content"] if b["type"] == "tool_use"]
        init = next(e for e in events if e.get("subtype") == "init")
        usage = result["usage"]
        return {"scenario": scenario["id"], "arm": arm, "model": model, "repeat": repeat,
                "attempt": attempt, "cli": init.get("claude_code_version"),
                "seconds": round(time.time() - start, 1),
                "tokens": {k: usage[k] for k in ("input_tokens", "output_tokens",
                           "cache_read_input_tokens", "cache_creation_input_tokens")},
                "tool_calls": calls, "answer": scrub(result["result"], tmp)}


def cmd_answers(args):
    path = HERE / f"answers-{args.arm}-{args.split}.jsonl"
    done = {(r["scenario"], r["model"], r["repeat"]) for r in load(path)}
    jobs = [(s, m, n) for n in (1, 2, 3) for s in SCENARIOS for m in MODELS
            if s["split"] == args.split and (not args.only or s["id"] in args.only)
            and (not args.model or m == args.model) and (s["id"], m, n) not in done]
    with cf.ThreadPoolExecutor(5) as pool, path.open("a") as out:
        futures = [pool.submit(answer, s, args.arm, args.ref, m, n) for s, m, n in jobs]
        for f in cf.as_completed(futures):
            r = f.result()
            out.write(json.dumps(r, ensure_ascii=False) + "\n")
            out.flush()
            print(r["scenario"], r["model"], r["repeat"], r["seconds"], flush=True)


def load(path):
    return [json.loads(x) for x in path.read_text().splitlines()] if path.exists() else []


JUDGE_PROMPT = """You score answers that an assistant gave to one request. Use no tools.
Apply only the criterion. Style, tables, labels, length and method names do not matter.
Judge what the answer says, not what it might have meant. If a criterion joins two
conditions with AND, both must hold. Write in English.

<request>
{prompt}
</request>
{files}
<criterion>
{criterion}
</criterion>

{answers}

Return only JSON: {{"scores": [{{"id": "...", "pass": true, "reason": "one sentence with a short quote"}}]}}
with one entry per answer, in the order given."""


def ask_judge(judge, prompt):
    with tempfile.TemporaryDirectory(prefix="tt-judge-") as tmp:
        if judge.startswith("claude"):
            events = claude(prompt, judge, tmp, "")
            text = next(e for e in events if e["type"] == "result")["result"]
        else:
            last = Path(tmp, "last.txt")
            subprocess.run(["codex", "exec", "--ephemeral", "--ignore-user-config",
                            "--skip-git-repo-check", "-s", "read-only", "-m", judge,
                            "-c", "model_reasoning_effort=medium", "-o", str(last), "-"],
                           input=prompt, cwd=tmp, env=clean_env(), text=True,
                           capture_output=True, timeout=900, check=True)
            text = last.read_text()
        return json.loads(text[text.index("{"):text.rindex("}") + 1])["scores"]


def cmd_judge(args):
    rows = [r for arm in args.arms for r in load(HERE / f"answers-{arm}-{args.split}.jsonl")]
    rng = random.Random(args.batch)
    rng.shuffle(rows)
    key, jobs = {}, []
    for s in SCENARIOS:
        mine = [r for r in rows if r["scenario"] == s["id"]]
        if not mine:
            continue
        parts = []
        for i, r in enumerate(mine):
            code = f"{s['id']}-{i + 1:02d}"
            key[code] = {k: r[k] for k in ("scenario", "arm", "model", "repeat")}
            parts.append(f'<answer id="{code}">\n{r["answer"]}\n</answer>')
        files = "".join(f'\n<file path="{n}">\n{b}</file>\n' for n, b in s["files"].items())
        prompt = JUDGE_PROMPT.format(prompt=s["prompt"], files=files,
                                     criterion=s["pass_criterion"], answers="\n\n".join(parts))
        jobs += [(j, s["id"], [p.split('"')[1] for p in parts], prompt) for j in JUDGES]

    def work(job):
        judge, sid, codes, prompt = job
        scores = ask_judge(judge, prompt)
        assert [x["id"] for x in scores] == codes, (judge, sid, scores)
        assert all(isinstance(x["pass"], bool) for x in scores), (judge, sid)
        return judge, scores

    verdicts = {}
    with cf.ThreadPoolExecutor(5) as pool:
        for judge, scores in pool.map(work, jobs):
            for x in scores:
                verdicts.setdefault(x["id"], {})[judge] = {"pass": x["pass"], "reason": x["reason"]}
    (HERE / f"key-{args.batch}.json").write_text(json.dumps(key, indent=1) + "\n")
    (HERE / f"scores-{args.batch}.json").write_text(
        json.dumps(verdicts, indent=1, ensure_ascii=False) + "\n")
    split = [c for c, v in verdicts.items() if len({x["pass"] for x in v.values()}) > 1]
    print("judges differ on:", split)


def cmd_summary(args):
    key = json.loads((HERE / f"key-{args.batch}.json").read_text())
    scores = json.loads((HERE / f"scores-{args.batch}.json").read_text())
    tie = HERE / f"decisions-{args.batch}.json"
    decisions = json.loads(tie.read_text()) if tie.exists() else {}
    kind = {s["id"]: s["kind"] for s in SCENARIOS}
    cells = {}
    for code, k in key.items():
        votes = {v["pass"] for v in scores[code].values()}
        ok = votes.pop() if len(votes) == 1 else decisions[code]["pass"]
        cells.setdefault((k["scenario"], k["model"]), {}).setdefault(k["arm"], []).append(ok)
    arms = sorted({a for c in cells.values() for a in c}, reverse=True)
    print("scenario | model |", " | ".join(arms))
    for (s, m), c in sorted(cells.items(), key=lambda x: (x[0][1], int(re.sub(r"\D", "", x[0][0].split("-")[0])))):
        print(f"{s} | {m} |", " | ".join(f"{sum(c[a])}/{len(c[a])}" for a in arms))
    for arm in arms:
        for kd in ("trap", "simple", "control"):
            got = [x for (s, _), c in cells.items() if kind[s] == kd for x in c[arm]]
            print(arm, kd, f"{sum(got)}/{len(got)}")
        per = {}
        for (s, _), c in cells.items():
            if kind[s] == "trap":
                per.setdefault(s, []).extend(c[arm])
        rates, rng = [statistics.mean(v) for v in per.values()], random.Random(0)
        boot = sorted(statistics.mean(rng.choices(rates, k=len(rates))) for _ in range(10000))
        print(f"{arm} trap pass rate {statistics.mean(rates):.3f}, 95% interval over "
              f"scenarios {boot[249]:.3f}..{boot[9749]:.3f}")
    if len(arms) == 2:
        old, new = args.before, next(a for a in arms if a != args.before)
        ids = sorted({s for s, _ in cells if kind[s] == "trap"})
        rate = lambda s, a: statistics.mean(x for (i, _), c in cells.items() if i == s for x in c[a])
        diff = {s: rate(s, new) - rate(s, old) for s in ids}
        rng = random.Random(0)
        boot = sorted(statistics.mean(rng.choices(list(diff.values()), k=len(ids))) for _ in range(10000))
        print(f"trap difference {statistics.mean(diff.values()):+.3f}, 95% interval {boot[249]:+.3f}..{boot[9749]:+.3f}")
    for arm in arms:
        rows = load(HERE / f"answers-{arm}-{args.split}.jsonl")
        for m in MODELS:
            for kd in ("trap", "simple", "control"):
                mine = [r for r in rows if r["model"] == m and kind[r["scenario"]] == kd]
                if mine:
                    med = lambda f: round(statistics.median(map(f, mine)), 1)
                    print(arm, m, kd, "median words", med(lambda r: len(r["answer"].split())),
                          "output tokens", med(lambda r: r["tokens"]["output_tokens"]),
                          "seconds", med(lambda r: r["seconds"]))


p = argparse.ArgumentParser()
sub = p.add_subparsers(required=True)
a = sub.add_parser("answers"); a.set_defaults(f=cmd_answers)
a.add_argument("--arm", required=True); a.add_argument("--ref", required=True)
a.add_argument("--split", required=True); a.add_argument("--only", nargs="*"); a.add_argument("--model")
for name, f in (("judge", cmd_judge), ("summary", cmd_summary)):
    a = sub.add_parser(name); a.set_defaults(f=f)
    a.add_argument("--batch", required=True); a.add_argument("--split", default="dev")
    a.add_argument("--arms", nargs="*"); a.add_argument("--before", default="v1.2.1")
if __name__ == "__main__":
    args = p.parse_args()
    args.f(args)
