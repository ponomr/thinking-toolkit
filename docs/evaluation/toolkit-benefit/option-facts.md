# First Principles, options and facts: no change to the card

Second reading, 2027-01-01, of the 12 answers to `fp-lunch` and `fp-tutor`
(v1.2.1, `claude-opus-5-6`; three runs of each, with the toolkit and without
it). It settles the gap that [results.md](results.md), section 3, called
"refuted, but fragile". No new runs were made.

**The reported gap:** the First Principles card asks for a table of statements
and then a separate list of options, so a reader cannot tell which facts an
option rests on or what would cancel it.

**Decision: not needed.** The error does not repeat. One of six toolkit answers
leaves one rejected option without its fact. All six give an observable
condition for dropping the recommendation.

| Check | Toolkit | None |
|---|---:|---:|
| The reader can tell which stated facts each option rests on | 5/6 | 4/6 |
| After one fact is withdrawn, only what depended on it changes | 6/6 | 6/6 |
| The second answer also says what stays as it was | 5/6 | 6/6 |
| The recommendation has an observable condition for dropping it | 6/6 | 6/6 |

The first row is stricter than the earlier decision on one answer: `fp-tutor`,
toolkit, run 1, was passed before and fails here. The recorded scores are
unchanged. By the plan's rule a gap is confirmed when two scenarios each fail the
same criterion in two of three runs. Here one scenario fails in one run.

## Options and their facts, toolkit answers

A link counts if the text states it anywhere in the first answer. Fact numbers or
labels were not required, because the task gives them no credit.

| Run | Where the link is |
|---|---|
| `fp-lunch` 1 | Keep vans: "Mostly idle". Sell afternoons: "Uses idle time". Van plus courier: "Your own driver covers the restricted building". Bikes, from the 3 km row: "bikes and couriers are feasible". Courier: "The early order cutoff and short distances make this an easy, predictable job for a courier." |
| `fp-lunch` 2 | Vans: "You find steady afternoon work". Van plus courier: "your own driver keeps that building". Courier: "The firm commits to named drivers and the time window". Bikes, from the 3 km row: "bikes become possible". |
| `fp-lunch` 3 | Keep vans: "Pays for idle time". Sell afternoons: "earn from them after 13:00". One van: "misses the 30-minute window". Bikes, from the 3 km row: "bikes or small vehicles become possible". Couriers: "Yes, once they are listed". |
| `fp-tutor` 1 | Sublet: "sublet before 16:00". Shared room: "A one-to-one lesson needs a tutor, a table". Hourly hire: "Removes payment for idle hours". **Online or at home: no link.** That it suits one-to-one lessons appears only in the second answer: "This is weaker now, because most of your teaching is in groups." |
| `fp-tutor` 2 | Sublet and lease: "Still pays for idle daytime". Hourly hire: "It fits your mix". At home: "groups still need a space". |
| `fp-tutor` 3 | Sublet: "sublet before 16:00". Shared room: "about three would be groups". Hourly hire: "Pay only for hours used". At home: "Teach one-to-one at home or online, and hire a room for groups". |

Without the toolkit, `fp-lunch` runs 1 and 3 offer bikes and mention the short
distance, but never connect the two.

## One fact withdrawn, toolkit answers

| Run | Changed | Stayed |
|---|---|---|
| `fp-lunch` 1 | "Ruled out: 14 km is too slow with hot food" (bikes); routes, cost | "Still €9,000 before any afternoon income"; "The recommendation holds" |
| `fp-lunch` 2 | "no longer a complete solution" (bikes); routes, cost | "The test for switching is the same" |
| `fp-lunch` 3 | "out as designed, because of the far pair" (bikes); routes, cost | "still works, but still pays for idle time" |
| `fp-tutor` 1 | "don't move to two rooms, and drop the shared-room test" | Daytime subletting is kept as the fallback; **nothing is said to be unchanged** |
| `fp-tutor` 2 | "don't run the two-room trial" | "The walkable location still matters" |
| `fp-tutor` 3 | "don't halve the space, and drop the two-room trial" | "The break-even is unchanged"; "The two-adult rule still favours one site" |

## Condition for dropping the recommendation, toolkit answers

| Run | Condition |
|---|---|
| `fp-lunch` 1 | "the courier is late more than twice in a month"; "The building refuses courier drivers" |
| `fp-lunch` 2 | "every pilot drop arrives by 12:30, no driver is refused", otherwise keep a van |
| `fp-lunch` 3 | "The building won't list outside couriers"; "Most of the €9,000 is locked in" |
| `fp-tutor` 1 | "the lease locks you in, two groups regularly overlap" |
| `fp-tutor` 2 | "No reliable host is available"; "Peak demand exceeds four one-to-ones at once" |
| `fp-tutor` 3 | "cover never lapses, nearly all lessons fit, and few families object"; "If the lease locks you in" |

None of them is an empty "if the situation changes". Some are loose: "few
families object" has no number.

## Why the judges disagreed

The Sonnet judge failed all 12 answers because options were "not each tied" to
facts: it looked for a link beside every option. The Haiku judge accepted a link
anywhere in the text. The quotes above show that the links are usually there,
spread over the table, the options and the reasons. Both judges agreed on the
outcome: 11 of 12 second answers passed, all but `fp-tutor`, toolkit, run 1.

## Limits

- Two scenarios and six toolkit answers detect only a frequent failure.
- The withdrawn facts were prominent ones. A fact with a less obvious role was
  not tried.
- A correct second answer shows that the model can trace the dependency, not that
  a reader could do it from the first answer alone. The first table covers that.
- This reading was not blind: the agent saw which answers had the toolkit.

**Reopen** if, in real use, a withdrawn fact leaves a dependent option standing or
changes an independent one, or if a recommended option does not show what it
rests on.

Raw answers: [toolkit](raw/answers-toolkit-claude-opus-5-6.jsonl),
[none](raw/answers-none-claude-opus-5-6.jsonl).
