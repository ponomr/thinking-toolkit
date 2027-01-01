# Results: no large benefit found, method choice is good, most reported gaps are not there

Measured 2027-01-01 on v1.2.1 (`2aa8162`) with `claude-opus-5-6`, by the
[plan](PLAN.md) committed before the first run. 210 answers: 35 invented
requests, three fresh sessions each, with the toolkit and without it.

| Question | Answer |
|---|---|
| Does the toolkit improve answers? | **No large effect.** Criteria met: 95.3% with it, 89.6% without. Difference +5.7 points, 95% interval +1.1 to +10.8. The plan asked for +10. |
| Does it choose the right method? | **Yes.** 95% correct, interval 88-100%, over 22 requests where the choice was open. |
| Which reported gaps are real? | **One of ten met the plan's rule,** and the model shows it without the toolkit too: the first check after an Ishikawa diagram. |

No card or routing text was changed.

## 1. Benefit

| Requests | Number | Toolkit | None | Difference, 95% interval |
|---|---:|---:|---:|---|
| All | 35 | 0.953 | 0.896 | +0.057 (+0.011 to +0.108) |
| Development | 19 | 0.969 | 0.879 | +0.091 (+0.026 to +0.170) |
| Held out | 16 | 0.934 | 0.917 | +0.017 (-0.035 to +0.080) |
| Toolkit chooses a method | 17 | 0.993 | 0.912 | +0.082 (+0.020 to +0.154) |
| Method named in the request | 13 | 0.940 | 0.880 | +0.060 (-0.009 to +0.154) |
| No method needed | 5 | 0.850 | 0.883 | -0.033 (-0.100 to 0.000) |

**Where the gain comes from.** With the toolkit, answers more often set a next
check, a decision date or a way to verify the fix. The skill's own text asks for
these, so part of the gain is the skill being scored on what it prescribes. This
split was made after the scores were open:

| Criteria counted | Difference, 95% interval |
|---|---|
| All | +0.057 (+0.011 to +0.108) |
| Without the five about follow-up (`verify`, `deadline`, `next_check`, `signal`, `cancel`) | +0.024 (-0.013 to +0.063) |
| Only the `key` ones, about the main conclusion | +0.013 (-0.006 to +0.038) |

The main conclusion was nearly always right in both arms. The clearest single
gain is `hc-booking`: the Hard Choice card led to the return deadline and its
cost in 3 of 3 answers, against 1 of 3 without it.

**Usefulness, 0-10 (secondary):** 7.6 with the toolkit, 7.7 without, difference
-0.1 (-0.5 to +0.2). On the five simple questions it is lower by 1.9 (1.4 to
2.4): the answers are just as correct but twice as long, and all 15 add a remark
about the toolkit.

**Price of use**, medians; price is the mean at list prices with the 5-minute cache:

| | Words | Output tokens | Seconds | USD |
|---|---:|---:|---:|---:|
| 30 requests, toolkit | 552 | 1,801 | 20.0 | 0.103 |
| 30 requests, none | 434 | 1,119 | 12.1 | 0.055 |
| 5 simple questions, toolkit | 90 | 441 | 6.1 | 0.049 |
| 5 simple questions, none | 48 | 98 | 2.5 | 0.031 |

The neutral-text arm was not run: by the amended plan it was needed only to
explain a benefit or a harm. It therefore remains unknown whether the small gain
comes from the content or from any extra instructions.

## 2. Method choice

Taken by code from the cards that each session opened.

| Requests | Number | Correct, 95% interval | Only acceptable cards opened |
|---|---:|---|---:|
| All with an open choice | 22 | 0.95 (0.88 to 1.00) | 0.89 |
| A method is expected | 17 | 0.94 (0.84 to 1.00) | 0.86 |
| No method needed | 5 | 1.00 in 15 of 15 runs | 1.00 |
| Held out | 10 | 0.90 (0.77 to 1.00) | 0.80 |

Two requests were not fully correct. `gap-editors` (one editor limits a
magazine) opened First Principles in all three runs, and an acceptable card in
only one; all three answers were still right. `live-cold` opened no card in one
of three runs. An interval that ends at 1.00 on five requests does not prove that
errors never happen.

## 3. Reported gaps

Runs in which the toolkit answer met every `key` criterion, or the choice was right.

| Gap | Runs | Without toolkit | Verdict |
|---|---:|---:|---|
| Running incident goes to Five Whys (issue #5) | 8/9 to OODA Loop, 0/9 to a cause analysis | - | **Refuted** |
| No outcome "no method needed" | 15/15 opened no card | - | **Refuted** as behavior; the text still does not say it |
| Five Whys step 6 drops a cause that was enough alone | 9/9 | 9/9 | **Refuted** |
| Ishikawa: no comparison of where the effect is and is not | 6/6 | 6/6 | **Refuted** |
| Ishikawa: no result that would disprove a candidate | 6/6 | 6/6 | **Refuted** |
| Ishikawa: the first check does not separate the candidates | 0/6 | 0/6 | **Confirmed**, see below |
| Hard Choice: no path, deadline and cost of return | 6/6 | 4/6 | **Refuted** |
| No Theory of Constraints card | 6/6 | 6/6 | **Refuted**: answers are right without it |
| No card for a probability forecast | 6/6 | 6/6 | **Refuted**: answers are right without it |
| First Principles does not test the supporting belief first (THINK-5) | 6/6 | 6/6 | **Refuted** |
| First Principles does not link options to facts (THINK-6) | 5/6 | 4/6 | **Refuted, but fragile,** see below |
| First Principles mixes role and basis (THINK-8) | 6/6 | 6/6 | **Refuted** |

The plan listed Ishikawa as one gap with three criteria; the table shows them
separately, which is how ten gaps become twelve rows.

**Ishikawa, first check.** Answers to `ish-jars` start with records and an
inspection of the capping head and run line B at the old speed third. Answers to
`ish-noshow` read a reminder text or walk the route before calling patients. The
separating test is present but not first. Two cautions: the result is the same
without the toolkit, so the card does not cause it; and the exact dates of each
change, which several answers check first, can also separate the candidates, so
the criterion may be too strict. The follow-up task starts by settling that.

**First Principles, options and facts.** All 12 `option_facts` checks were
disputed: the Sonnet judge failed every one and the Haiku judge passed every one.
The verdict rests on the maintainer's agent, who passed 10. With Sonnet's reading
the gap would be confirmed. The direct test is clearer: after one fact was
withdrawn, 5 of 6 answers changed only what depended on it and said what stayed.

A second reading of all 12 answers, with quotes, settled it: the card stays as it
is. See [option-facts.md](option-facts.md).

## 4. Another project's published numbers

The gaps came from comparing this toolkit with `tjboudreaux/cc-thinking-skills`
at `7b8fece`. Its figures were recounted from its result files; its code was read
and not run.

| Claim | Recount |
|---|---|
| scientific-method, earlier version: +4.0 points on 426 tasks | Holds: 19 against 2 discordant, exact p = 0.0002. The control was filler text, not "no skill". No raw answers are kept. |
| The same skill, current version | 50 of 100 correct against 55 without a skill; 5 against 10 discordant, p = 0.30. The file hash matches the published skill. |
| "22 of 36 proven" | Three comparisons per skill. 17 of the 22 won 2 to 1, which a useless skill does in half of all cases. All skills together: 60 wins, 46 losses, 2 ties, p = 0.21. |
| Balanced accuracy of 0.5 at 100% accuracy | A calculation error: by definition it must be 1.0. The figures fit correct "no" answers never being counted. Four files show exactly this; in four more the value is also far below the accuracy. |

Two more points from its test bench. The routing test drops failed calls from the
total and tells the router that "none" is often correct. The treatment prompt
asks for substantive use of a guide, while the control gets meaningless padding.

## Where this is weak

- **Ceiling.** Without the toolkit, 23 of 35 requests already met every
  criterion. Such requests cannot show a benefit. Harder or longer tasks, or a
  weaker model, may give another result.
- **One model, one vendor.** Both judges are Claude models too. There was no quota
  for a judge from another vendor.
- **No human scored a sample,** so the judges are not checked against the owner.
- **The same agent** wrote the scenarios and the criteria and decided 20 disputed
  checks. The arm was hidden, but a table in the style of a card hints at it.
  Judges agreed on 571 of 600 checks.
- **Masking damaged some text.** "A Thinking Toolkit model" became "a the guide
  model", and one judge marked it down. The five simple questions were scored
  again with a readable mask: the usefulness difference stayed (-1.9).
- **Explicit requests only.** All requests were in English, one message long
  (two with a follow-up), and had the facts inside.
- Two scenarios per gap find only a frequent failure.

Deviations from the plan: the amendment before the full run, the second scoring
of five questions, and the split by kind of criterion, which was not planned.

## What to change

| Change | File | Basis |
|---|---|---|
| Decide whether the first check must separate the leading candidates, then say so | `references/ishikawa-diagram.md`, steps 7-8 | `ish-jars`, `ish-noshow`, 0 of 6 |

Nothing else here justifies a change of text. Reopen a refuted gap when it shows
up in real use.

## Files

- Raw answers with opened cards, tokens and time: [toolkit](raw/answers-toolkit-claude-opus-5-6.jsonl),
  [none](raw/answers-none-claude-opus-5-6.jsonl).
- [Scores](scores-full.json), [mapping](key-full.json), [decisions](decisions-full.json);
  second scoring of the simple questions: [scores](scores-nomethod.json), [mapping](key-nomethod.json).
- Recount: `python3 run.py summary --batch full`, `python3 run.py routing`,
  `python3 run.py summary --batch nomethod`.

Cost: 210 answers and 80 judge calls, 17.4 USD at list prices, on the subscription.
