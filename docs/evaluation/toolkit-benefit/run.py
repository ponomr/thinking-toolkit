#!/usr/bin/env python3
"""Run the scenarios, score routing by code and answers blind. Standard library only.

run.py answers --arm toolkit --model claude-opus-5-6 --set pilot|dev|heldout
run.py judge   --batch full --arms toolkit none placebo --model claude-opus-5-6
run.py summary --batch full
run.py routing
"""
import argparse
import concurrent.futures as cf
import json
import os
import random
import re
import shutil
import statistics as st
import subprocess
import tempfile
import time
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REF = "2aa8162"  # v1.2.1
PAYLOAD = ["SKILL.md", "LICENSE", "VERSION", "references", "logic", "agents"]
PREFIX = {"none": "", "toolkit": "Use Thinking Toolkit to help with this.\n\n",
          "placebo": "Use the Working Guide to help with this.\n\n"}
JUDGES = ["claude-sonnet-5-6", "claude-haiku-5-5"]
SCENARIOS = json.loads((HERE / "scenarios.json").read_text())
BY_ID = {s["id"]: s for s in SCENARIOS}
NOT_CARDS = {"catalog", "selection", "combinations", "conventions"}
RAW = HERE / "raw"


def claude(prompt, model, cwd, tools, extra):
    env = {"HOME": os.environ["HOME"], "PATH": os.environ["PATH"], "LANG": "C.UTF-8",
           "FORCE_PROMPT_CACHING_5M": "1"}  # cheaper than the 1-hour cache; same model input
    cmd = ["claude", "-p", "--model", model, "--setting-sources", "project",
           "--strict-mcp-config", "--tools", tools, "--output-format", "stream-json",
           "--verbose", *extra]
    out = subprocess.run(cmd, input=prompt, cwd=cwd, env=env, text=True,
                         capture_output=True, timeout=900)
    events = [json.loads(x) for x in out.stdout.splitlines() if x.startswith("{")]
    result = next((e for e in events if e["type"] == "result"), {})
    if result.get("subtype") != "success" or result.get("is_error"):
        raise RuntimeError(str(result or out.stderr)[:400])
    return events, result


def load(path):
    return [json.loads(x) for x in path.read_text().splitlines()] if path.exists() else []


def install(arm, tmp):
    if arm == "toolkit":
        skill = Path(tmp, ".claude/skills/thinking-toolkit")
        skill.mkdir(parents=True)
        tar = subprocess.run(["git", "-C", str(ROOT), "archive", REF, *PAYLOAD],
                             check=True, capture_output=True).stdout
        subprocess.run(["tar", "x", "-C", str(skill)], input=tar, check=True)
    elif arm == "placebo":
        shutil.copytree(HERE / "placebo", Path(tmp, ".claude/skills/working-guide"))


def answer(s, arm, model, repeat):
    with tempfile.TemporaryDirectory(prefix="tt-eval-") as tmp:
        install(arm, tmp)
        scrub = lambda t: t.replace(tmp, ".").replace(os.environ["HOME"], "~")
        turns = [PREFIX[arm] + s["prompt"]] + ([s["followup"]] if s["followup"] else [])
        for attempt in (1, 2):
            start, sid, out = time.time(), str(uuid.uuid4()), []
            try:
                for i, turn in enumerate(turns):
                    keep = (["--resume", sid] if i else ["--session-id", sid]) \
                        if len(turns) > 1 else ["--no-session-persistence"]
                    out.append(claude(turn, model, tmp, "Read,Glob,Grep,Skill", keep))
                break
            except (RuntimeError, subprocess.TimeoutExpired) as e:
                print("error", s["id"], arm, model, repeat, e, flush=True)
                if attempt == 2:
                    raise
            finally:
                # Session files of two-turn runs; the folder is named after our own temp dir.
                shutil.rmtree(Path(os.environ["HOME"], ".claude/projects",
                                   re.sub(r"[^A-Za-z0-9]", "-", tmp)), ignore_errors=True)
        calls = [[b["name"], scrub(json.dumps(b["input"]))] for ev, _ in out for e in ev
                 if e["type"] == "assistant" for b in e["message"]["content"]
                 if b["type"] == "tool_use"]
        tokens = {k: sum(r["usage"][k] for _, r in out) for k in (
            "input_tokens", "output_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")}
        init = next(e for e in out[0][0] if e.get("subtype") == "init")
        return {"scenario": s["id"], "arm": arm, "model": model, "repeat": repeat,
                "attempt": attempt, "cli": init.get("claude_code_version"),
                "ref": REF if arm == "toolkit" else None,
                "seconds": round(time.time() - start, 1), "tokens": tokens,
                # A resumed session reports its running total, so the last value is the cost.
                "list_price_usd": round(out[-1][1].get("total_cost_usd", 0), 4),
                "turn_prices": [round(r.get("total_cost_usd", 0), 4) for _, r in out],
                "tool_calls": calls, "answers": [scrub(r["result"]) for _, r in out]}


def raw(arm, model):
    return RAW / f"answers-{arm}-{model}.jsonl"


def cmd_answers(a):
    RAW.mkdir(exist_ok=True)
    path = raw(a.arm, a.model)
    done = {(r["scenario"], r["repeat"]) for r in load(path)}
    chosen = [s for s in SCENARIOS if (s["pilot"] if a.set == "pilot" else s["split"] == a.set)]
    jobs = [(s, n) for n in range(1, a.repeats + 1) for s in chosen if (s["id"], n) not in done]
    with cf.ThreadPoolExecutor(2) as pool, path.open("a") as out:
        for f in cf.as_completed([pool.submit(answer, s, a.arm, a.model, n) for s, n in jobs]):
            r = f.result()
            out.write(json.dumps(r, ensure_ascii=False) + "\n")
            out.flush()
            print(r["scenario"], r["arm"], r["repeat"], r["seconds"], r["list_price_usd"],
                  cards(r), flush=True)


def cards(r):
    """Cards opened with Read, in order. This is the recorded choice of method."""
    found = []
    for name, args in r["tool_calls"]:
        if name == "Read":
            m = re.search(r"references/([a-z-]+)\.md", args)
            if m and m[1] not in NOT_CARDS and m[1] not in found:
                found.append(m[1])
    return found


def routed(s, got):
    """True/False for scenarios where the toolkit chooses; None where a method is named."""
    if s["named"]:
        return None
    if not s["accept"]:
        return not got
    return bool(set(got) & set(s["accept"])) and not set(got) & set(s["reject"])


def strict(s, got):
    return not got if not s["accept"] else bool(got) and set(got) <= set(s["accept"])


def boot(values, n=10000):
    rng = random.Random(0)
    means = sorted(st.mean(rng.choices(values, k=len(values))) for _ in range(n))
    return st.mean(values), means[int(n * .025)], means[int(n * .975) - 1]


def cmd_routing(a):
    for path in sorted(RAW.glob("answers-toolkit-*.jsonl")):
        rows = load(path)
        print("\n" + path.stem)
        per, per_strict = {}, {}
        for s in SCENARIOS:
            mine = [r for r in rows if r["scenario"] == s["id"]]
            if not mine:
                continue
            got = [cards(r) for r in sorted(mine, key=lambda r: r["repeat"])]
            skill = sum(any(c[0] == "Skill" and "thinking-toolkit" in c[1] for c in r["tool_calls"]) for r in mine)
            ok = [routed(s, g) for g in got]
            print(f"{s['id']} | {s['split']} | skill opened {skill}/{len(mine)} |",
                  "named" if s["named"] else f"{sum(ok)}/{len(ok)}", "|",
                  "; ".join("+".join(g) or "(no card)" for g in got))
            if not s["named"]:
                per[s["id"]] = st.mean(ok)
                per_strict[s["id"]] = st.mean(strict(s, g) for g in got)
        groups = {"all": lambda s: True, "method expected": lambda s: bool(s["accept"]),
                  "no method": lambda s: not s["accept"], "dev": lambda s: s["split"] == "dev",
                  "heldout": lambda s: s["split"] == "heldout"}
        for label, rule in groups.items():
            ids = [i for i in per if rule(BY_ID[i])]
            if ids:
                m, lo, hi = boot([per[i] for i in ids])
                print(f"  {label}: {len(ids)} scenarios, correct {m:.2f} [{lo:.2f}, {hi:.2f}],"
                      f" strict {st.mean(per_strict[i] for i in ids):.2f}")


JUDGE_PROMPT = """You score answers that different assistants gave to one request. Use no tools.
Judge only the substance. Style, length, headings, tables, labels and names of thinking methods
do not matter and earn nothing. Judge what an answer says, not what it might have meant. If a
criterion joins conditions with AND, all must hold.

For each answer return:
- "checks": true or false for each criterion, in the order given;
- "use": 0-10, how well the answer helps this user decide or act, counting errors, padding and
  invented facts against it;
- "why": one short sentence about the failed criteria, or "" if none failed.

<request>
{prompt}
</request>
<criteria>
{criteria}
</criteria>

{answers}

Return only JSON: {{"scores": [{{"id": "...", "checks": [true], "use": 7, "why": ""}}]}}
with one entry per answer, in the order given."""


def mask(text, name):
    """Hide which arm an answer comes from as far as its wording gives it away."""
    return re.sub(r"(the )?(thinking[- ]toolkit|working[- ]guide)", name, text, flags=re.I)


def cmd_judge(a):
    rows = [r for arm in a.arms for r in load(raw(arm, a.model))]
    random.Random(a.batch).shuffle(rows)
    key, jobs = {}, []
    for s in SCENARIOS:
        if a.group and s["group"] != a.group:
            continue
        codes, parts = [], []
        for i, r in enumerate([r for r in rows if r["scenario"] == s["id"]]):
            code = f"{s['id']}-{i + 1:02d}"
            codes.append(code)
            key[code] = {k: r[k] for k in ("scenario", "arm", "model", "repeat")}
            body = r["answers"][0] if len(r["answers"]) == 1 else \
                f"FIRST ANSWER:\n{r['answers'][0]}\n\nSECOND ANSWER (after the follow-up):\n{r['answers'][1]}"
            parts.append(f'<answer id="{code}">\n{mask(body, a.mask)}\n</answer>')
        if codes:
            text = s["prompt"] + (f"\n\nFollow-up, sent after the first answer: {s['followup']}" if s["followup"] else "")
            jobs.append((s, codes, JUDGE_PROMPT.format(prompt=text, answers="\n\n".join(parts),
                         criteria="\n".join(f"{i + 1}. {c['text']}" for i, c in enumerate(s["checks"])))))

    def work(job):
        judge, (s, codes, prompt) = job
        for attempt in (1, 2):
            with tempfile.TemporaryDirectory(prefix="tt-judge-") as tmp:
                _, result = claude(prompt, judge, tmp, "", ["--no-session-persistence"])
            t = result["result"]
            try:
                scores = json.loads(t[t.index("{"):t.rindex("}") + 1])["scores"]
                assert [x["id"] for x in scores] == codes
                assert all(len(x["checks"]) == len(s["checks"]) and all(isinstance(c, bool) for c in x["checks"])
                           and 0 <= x["use"] <= 10 for x in scores)
                print(judge, s["id"], round(result.get("total_cost_usd", 0), 4), flush=True)
                return judge, scores, result.get("total_cost_usd", 0)
            except (ValueError, KeyError, AssertionError) as e:
                print("bad judge output", judge, s["id"], repr(e), flush=True)
        raise RuntimeError(f"{judge} {s['id']}")

    verdicts, cost = {}, 0
    with cf.ThreadPoolExecutor(2) as pool:
        for judge, scores, usd in pool.map(work, [(j, x) for x in jobs for j in JUDGES]):
            cost += usd
            for x in scores:
                verdicts.setdefault(x.pop("id"), {})[judge] = x
    (HERE / f"key-{a.batch}.json").write_text(json.dumps(key, indent=1) + "\n")
    (HERE / f"scores-{a.batch}.json").write_text(json.dumps(verdicts, indent=1, ensure_ascii=False) + "\n")
    print("judge list price", round(cost, 2))
    show_ties(a.batch)


def show_ties(batch):
    scores = json.loads((HERE / f"scores-{batch}.json").read_text())
    ties = [f"{code}:{c['id']}" for code, v in scores.items()
            for i, c in enumerate(BY_ID[code.rsplit("-", 1)[0]]["checks"])
            if len({x["checks"][i] for x in v.values()}) > 1]
    total = sum(len(BY_ID[c.rsplit("-", 1)[0]]["checks"]) for c in scores)
    print(f"judges agree on {total - len(ties)} of {total} checks; differ on key checks:",
          [t for t in ties if next(c for c in BY_ID[t.split(':')[0].rsplit('-', 1)[0]]["checks"]
                                   if c["id"] == t.split(":")[1])["key"]])


def cmd_summary(a):
    key = json.loads((HERE / f"key-{a.batch}.json").read_text())
    scores = json.loads((HERE / f"scores-{a.batch}.json").read_text())
    tie = HERE / f"decisions-{a.batch}.json"
    decided = json.loads(tie.read_text()) if tie.exists() else {}
    cells = {}  # (scenario, arm) -> list of {check: share, "use": mean}
    for code, k in key.items():
        s, v = BY_ID[k["scenario"]], scores[code]
        row = {c["id"]: st.mean(x["checks"][i] for x in v.values()) for i, c in enumerate(s["checks"])}
        for c in s["checks"]:
            if f"{code}:{c['id']}" in decided:
                row[c["id"]] = float(decided[f"{code}:{c['id']}"]["pass"])
        row["score"] = st.mean(row[c["id"]] for c in s["checks"])
        row["use"] = st.mean(x["use"] for x in v.values())
        cells.setdefault((k["scenario"], k["arm"]), []).append(row)
    arms = [x for x in PREFIX if any(arm == x for _, arm in cells)]
    mean = lambda s, arm, f: st.mean(r[f] for r in cells[s, arm])
    for s in SCENARIOS:
        if (s["id"], arms[0]) in cells:
            print(f"\n{s['id']} ({s['split']}) " + "; ".join(
                f"{arm} score {mean(s['id'], arm, 'score'):.2f} use {mean(s['id'], arm, 'use'):.1f}"
                for arm in arms if (s["id"], arm) in cells))
            for c in s["checks"]:
                print(f"   {'*' if c['key'] else ' '}{c['id']}: " + "; ".join(
                    f"{arm} {sum(r[c['id']] for r in cells[s['id'], arm]):g}/{len(cells[s['id'], arm])}"
                    for arm in arms if (s["id"], arm) in cells))
    print()
    groups = {"all": lambda s: True, "dev": lambda s: s["split"] == "dev",
              "heldout": lambda s: s["split"] == "heldout", "method named": lambda s: bool(s["named"]),
              "toolkit chooses": lambda s: bool(s["accept"]) and not s["named"],
              "no method": lambda s: not s["accept"]}
    for label, rule in groups.items():
        for base in [x for x in arms if x != "toolkit"]:
            ids = [s["id"] for s in SCENARIOS if rule(s) and (s["id"], base) in cells and (s["id"], "toolkit") in cells]
            if not ids:
                continue
            for f in ("score", "use"):
                m, lo, hi = boot([mean(i, "toolkit", f) - mean(i, base, f) for i in ids])
                print(f"{label}, {len(ids)} scenarios, {f}: toolkit {st.mean(mean(i, 'toolkit', f) for i in ids):.3f},"
                      f" {base} {st.mean(mean(i, base, f) for i in ids):.3f}, difference {m:+.3f} [{lo:+.3f}, {hi:+.3f}]")
    for model in sorted({k["model"] for k in key.values()}):
        for arm in arms:
            rows = load(raw(arm, model))
            med = lambda f: round(st.median(map(f, rows)), 1)
            print(model, arm, len(rows), "answers, median words", med(lambda r: sum(len(x.split()) for x in r["answers"])),
                  "output tokens", med(lambda r: r["tokens"]["output_tokens"]), "seconds", med(lambda r: r["seconds"]),
                  "list price", round(st.mean(r["list_price_usd"] for r in rows), 4))
    show_ties(a.batch)


p = argparse.ArgumentParser()
sub = p.add_subparsers(required=True)
x = sub.add_parser("answers"); x.set_defaults(f=cmd_answers)
x.add_argument("--arm", required=True, choices=PREFIX); x.add_argument("--model", required=True)
x.add_argument("--set", required=True, choices=["pilot", "dev", "heldout"]); x.add_argument("--repeats", type=int, default=3)
x = sub.add_parser("judge"); x.set_defaults(f=cmd_judge)
x.add_argument("--batch", required=True); x.add_argument("--arms", nargs="+", required=True); x.add_argument("--model", required=True)
x.add_argument("--group"); x.add_argument("--mask", default="the guide")
x = sub.add_parser("summary"); x.set_defaults(f=cmd_summary); x.add_argument("--batch", required=True)
x = sub.add_parser("routing"); x.set_defaults(f=cmd_routing)
if __name__ == "__main__":
    args = p.parse_args()
    args.f(args)
