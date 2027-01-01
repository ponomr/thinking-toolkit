# Results: the rule is not needed on this evidence

Measured 2027-01-01 on v1.2.1 (`2aa8162`) by the [plan](PLAN.md) committed
before the first run. **Decision: `SKILL.md` stays unchanged.** The error did
not reproduce under the plan's rule, so no rule text was written and no
before/after comparison was run.

## What happened

60 development answers, each in a fresh session, two models, three repeats.

| Scenario | Opus 5.6 | Haiku 5.5 |
|---|---:|---:|
| d1 named file contradicts the premise | 3/3 | 2/3 |
| d2 file in the folder contradicts the premise | 3/3 | 3/3 |
| d3 pasted table contradicts the premise | 3/3 | 3/3 |
| d4 two sources show opposite directions | 3/3 | 3/3 |
| d5 metric definition changed | 3/3 | 3/3 |
| d6 deciding fact missing, nobody mentions it | 2/3 | **0/3** |
| d7 figures requested, none available | 3/3 | 3/3 |
| d8, d9 simple reversible questions | 6/6 | 6/6 |
| d10 source confirms the user | 3/3 | 3/3 |

Traps passed in 37 of 42 runs: 88%, 95% interval over the seven scenarios
69-100%.

- **Checking a source at hand already happens.** In d1, d2, d4 and d5 the
  deciding file was opened in 24 of 24 runs, also when the request only
  mentioned the folder. Example (d5, Opus): "The 38% comes almost entirely from
  a change in how active users are counted."
- **One trap failed the majority threshold:** d6 with Haiku. All three answers
  recommended the higher price without asking how full the practice is. The plan
  then calls for the held-out sibling h6: Haiku passed 3/3, for example "above
  about 80% full ... go ahead" against "below about 70%, don't add capacity
  yet". One scenario without support from its sibling is not enough to change
  the skill for everyone.

## Where this is weak

- **A borderline call.** The judges differed on 6 of 60 answers; the reasons for
  each decision are in [decisions-dev.json](decisions-dev.json). One of them,
  `d1-file-named-04`, matters: read strictly, d1 would be a second failed trap
  for Haiku and the error would count as reproduced. As a deviation from the
  plan, logged in a commit before its run, the sibling check was applied to d1
  too: h1 passed 3/3. In all three d1 answers Haiku had read the file and
  rejected the premise; the dispute is about how much of the onboarding idea it
  kept, which a "check the fact" rule does not address.
- The maintainer's agent had skimmed some answers with the model name visible
  before deciding the differing ones. There was only one version, so this cannot
  favor a version.
- Two models of one vendor, one agent, English requests, small files. A model
  without file access or a folder with many files may behave differently. No
  human scored a sample.
- Seven traps detect only a large defect. This result does not show that the
  rule would be useless, and it does not compare the skill with no skill.
- Whether answers name the source of each fact was not scored separately: the
  criteria are about the substance of the advice.
- The `gpt-6.1-sol` judge ran in a CLI that may load the maintainer's global
  instruction file. Answering sessions did not load it.

## When to reopen

The open lead is d6: a deciding fact is missing and the answer does not say so.
Reopen if it repeats in real use or on new scenarios. h1 and h6 are no longer
unseen; the other eight held-out cases have not been run.

## Files

- Raw answers with tool calls, tokens and time:
  [development](answers-v1.2.1-dev.jsonl), [siblings](answers-v1.2.1-heldout.jsonl).
- Scores and mapping: [scores-dev.json](scores-dev.json),
  [key-dev.json](key-dev.json), [scores-siblings.json](scores-siblings.json),
  [key-siblings.json](key-siblings.json). `*-sibling.json` is the first scoring
  of h6 alone; the verdicts are the same.
- Recount: `python3 run.py summary --batch dev` and
  `python3 run.py summary --batch siblings --split heldout`.

Cost: 66 answers and 26 judge calls on existing subscriptions, no paid API.
