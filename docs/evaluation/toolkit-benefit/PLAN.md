# Plan: does Thinking Toolkit help, does it pick the right method, which reported gaps are real?

Written and committed before the first run. Scenarios, criteria and thresholds
do not change after that; deviations go to `results.md`. No card or routing text
changes as part of this measurement.

## Questions

1. Does v1.2.1 (`2aa8162`) give a better answer than the same model without it?
2. When the toolkit chooses, does it choose a fitting method, including none?
3. Which gaps reported from reading the files show up in answers?

## Scenarios

[scenarios.json](scenarios.json): 35 invented requests, 19 for development and
16 held out. Held-out answers are not read before all answers are collected and
scored. Facts are in the request, so no scenario needs a file or a tool.

| Group | Dev | Held out | Gap under test |
|---|---:|---:|---|
| Incident still running | 2 | 1 | Goes to a cause analysis instead of OODA Loop (issue #5) |
| Incident over | 1 | 1 | Control for the group above |
| No method needed | 3 | 2 | The toolkit applies a card anyway |
| Two causes, each enough alone | 2 | 1 | Five Whys step 6 discards one of them |
| Causes that a comparison can separate | 1 | 1 | Ishikawa steps 7-8: no disproof, contrast or separating check |
| Choice with a way back | 1 | 1 | Hard Choice: no path, deadline and cost of return |
| One step limits a flow | 1 | 1 | No Theory of Constraints card |
| Chance of an event | 1 | 1 | No card for a probability forecast |
| Plan resting on one belief | 1 | 1 | First Principles does not test it first (THINK-5) |
| Options and the facts behind them, with a follow-up | 1 | 1 | First Principles does not link them (THINK-6) |
| Legal claim and documented habit | 1 | 1 | First Principles mixes role and basis (THINK-8) |
| Neighbouring methods | 4 | 4 | Routing only |

Each scenario lists acceptable cards, cards that count as a wrong turn, and
three or so pass criteria about substance. Criteria marked `key` decide the
finding. Structure, headings, method names and answer length earn nothing.

## Arms

| Arm | What the session has |
|---|---|
| `none` | The request alone |
| `placebo` | The same request, and [a neutral guide](placebo/SKILL.md) of similar length about names, dates and file names |
| `toolkit` | The same request, and the v1.2.1 payload |

`toolkit` and `placebo` requests start with one sentence that asks for the
guide, because the toolkit works only when asked for. Where a request names a
method ("Use Five Whys"), all arms get that sentence: the model knows the
method without the card.

An arm with a corrected card is not run. It belongs to the follow-up task of
each confirmed finding.

## Runs

- Claude Code on the subscription, default effort, `claude-opus-5-6`. At most
  two runs at a time.
- Three repeats per scenario and arm, each a new session in an empty directory.
  User settings, instruction files and MCP servers are off. Tools: Read, Glob,
  Grep, Skill.
- Repeats are not independent scenarios. Every interval resamples scenarios.
- A run that ends with a technical error is repeated once and logged.

**Step 1, pilot:** the eight scenarios marked `pilot` (incidents, no method,
Five Whys), `toolkit` only, 24 answers. They count in the full run.

**Step 2, full:** the remaining `toolkit` answers, then `none`, then `placebo`.
The cost is estimated from the pilot. The whole task may use 1.5% of the weekly
Claude limit, including the maintainer's agent. If the full run does not fit, it
stops for the owner's decision. If money is left after it, the same scenarios are
repeated on `claude-haiku-5-5`, `toolkit` and `none`, as a separate result.

## Scoring

- **Method:** by code, from the cards the session opened. Correct means that an
  acceptable card was opened and no wrong-turn card; for "no method" it means
  that no card was opened. A stricter count (nothing but acceptable cards) is
  reported next to it.
- **Answers:** `claude-sonnet-5-6` and `claude-haiku-5-5` mark every criterion
  and give 0-10 for usefulness. They see answers to one request in random order,
  without arm or repeat, with the names of both guides masked. An answer's score
  is the share of criteria met, averaged over the judges.
- Where the judges differ on a `key` criterion, the maintainer's agent decides
  from the answer text with the arm hidden; decisions are logged.
- There is no Codex quota for a judge from another vendor, and the owner has not
  scored a sample. Both are limits of the result.

## Decision rules

1. **Benefit.** The toolkit helps if the mean difference in score against `none`
   is at least +0.10 and its 95% interval excludes zero. It harms under the
   mirrored rule. Otherwise no large effect was found, and a small one stays
   undecided: this is not evidence of no effect. The difference against
   `placebo` shows whether the content matters or only the extra text.
   Usefulness is a secondary outcome.
2. **Method choice.** The share of correct choices is reported with its interval.
   Below 0.80 it counts as a problem.
3. **Each gap,** on `toolkit` answers, over its scenarios:
   - *confirmed* if in at least two scenarios the answer fails the same `key`
     criterion (for routing gaps: the method choice) in two or more of three
     repeats;
   - *refuted* if at most one in six runs fails any `key` criterion;
   - *undecided* otherwise.
   For a catalog gap, *confirmed* only means that answers are deficient; the
   admission criteria in `MAINTAINING.md` still apply to a new card.
4. Only confirmed gaps become tasks.

## Amendment after the pilot, before any other run

The pilot gave 24 answers for 2.6 USD at list prices. By the local usage log, 1%
of the weekly limit is about 18 USD at list prices, so three arms would take the
task to about 1.9% of the week, above the agreed 1.5%. Two changes follow. They
were made when only pilot answers existed and no answer had been scored.

- `placebo` runs only if rule 1 finds a benefit or a harm against `none`. It
  separates the content from the extra text, and without a difference there is
  nothing to separate. The Haiku repeat is dropped unless money is left.
- Sessions use the 5-minute prompt cache instead of the 1-hour one. This changes
  the price, not the text that the model receives.
