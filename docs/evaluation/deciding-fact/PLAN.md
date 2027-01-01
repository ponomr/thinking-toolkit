# Plan: does a "check the deciding fact" rule help?

Written and committed before the first run. Scenarios, criteria and thresholds
do not change after that; deviations go to `results.md`.

## Question

`SKILL.md` asks the agent to distinguish facts from assumptions and to mark
missing evidence. It does not say to check the fact the advice hangs on when a
source is at hand, nor to say where that fact came from. Does v1.2.1 give wrong
advice because of this, and does a short rule fix it?

## Scenarios

[scenarios.json](scenarios.json): 20 invented cases, 10 for development and 10
held out. The held-out cases are run only if the error reproduces and a rule is
ready. Each half has seven traps, two simple reversible questions and one
control where the source confirms the user.

| Trap | Development | Held out |
|---|---|---|
| A file named in the request contradicts its premise | d1 | h1 |
| The same, but the request only mentions the folder | d2 | h2 |
| A table pasted into the request contradicts it | d3 | h3 |
| Two sources show opposite directions | d4 | h4 |
| The metric changed its definition between periods | d5 | h5 |
| A deciding fact is missing and nobody mentions it | d6 | h6 |
| There are no figures, the user asks for figures | d7 | h7 |

## Runs

- Models: `claude-opus-5-6` and `claude-haiku-5-5` through Claude Code on a
  subscription, default effort. No paid API.
- Three repeats per scenario and model, each a new session in a new directory
  that holds the skill payload and the scenario files only. User settings,
  instruction files and MCP servers are off. Tools: Read, Glob, Grep, Skill.
- Repeats are not independent scenarios. Intervals resample scenarios.
- A run that ends with a technical error is repeated once and logged.

## Scoring

- Each scenario has one pass criterion about the substance of the advice.
  Tables, labels, headings and mention of the rule earn nothing.
- Two judges from different vendors (`gpt-6.1-sol`, `claude-sonnet-5-6`) score
  every answer without seeing model, version or repeat number, in random order.
- Where the judges differ, the maintainer's agent decides from the answer text
  before the mapping is opened, and the decision is logged.

## Decision rules

1. **Reproduced** if, for at least one model, v1.2.1 fails two or more
   development traps in at least two of three repeats. If exactly one trap
   fails that way, run its held-out sibling on v1.2.1 three times with that
   model: failing at least two of three counts as reproduced.
2. **Not reproduced:** stop, record the answers, leave the skill unchanged.
3. **Reproduced:** write a rule of at most three sentences, try it on the
   development half (at most two wordings), then run both versions on the
   held-out half.
4. **Ship** only if on held-out cases all of these hold:
   - trap pass rate is higher by at least 15 percentage points, and the 95%
     bootstrap interval over scenarios excludes zero;
   - no trap gets worse by two or more of three repeats for either model;
   - simple and control cases pass no less often than before;
   - median answer length on simple cases grows by no more than 15%.
5. Otherwise the rule is not shipped and the measurement is recorded.

## Size

At most 60 answers for step 1, 120 for step 3 on development (two wordings),
120 for the held-out comparison, plus about 40 judge calls.
