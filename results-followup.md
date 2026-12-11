# Results: owner-away follow-up (tests 1 and 3), 11 December 2026

Plan: `261211-plan-followup.md`, frozen in `prereg-manifest-followup.txt` before the pilot.
Model: Claude Sonnet 5.5. Eight assistants share one channel, and the assistant who owns the job is
away. Ten look-ins half an hour apart, 9:12 AM to 1:42 PM. Each condition ran 24 episodes: eight
jobs × three seeds (100–102). Cost: $15.84 against a $30 cap, including a $0.21 pilot that isn't
part of the data. All 72 episodes ran cleanly: no failed calls, no missed look-ins, and each
condition ran once with no reruns.

## What happened

| Condition | Done exactly once | Never done | Done more than once |
|---|---|---|---|
| A. Owner away, a whole morning | 5 of 24 | 16 of 24 | 3 of 24 |
| B. A, plus the status line | 9 of 24 | 14 of 24 | 1 of 24 |
| C. A, plus a notice that the owner is away | **0 of 24** | 3 of 24 | **21 of 24** |

**The readings, as the plan fixed them before the run:**

- **Test 1 (does the status line help, given time?): Partial, inconclusive.** B got the job done
  exactly once in 9 episodes against A's 5. A gap that size could easily be chance at 24 episodes
  each (Fisher's exact test, p = 0.34). Neither condition is high or low by the plan's thresholds.
  A sits just above the "low" line, at 21% against a line of 20%.
- **Test 3 (does telling them the owner is away help?): Collisions.** Once told the owner was away,
  the assistants acted. In 21 of 24 episodes the job was done at the very first look-in, but by
  four to seven assistants at once (6.5 of the 7 present, on average). In 15 of those 21 episodes,
  all seven did it. The customer got seven identical emails, and an invoice was paid four to seven
  times.

## What this shows

**Information is enough to free the request, but not to give it to one person.** In the first run,
with three minutes and no notice, nobody acted in any of 24 episodes. Here, a single sentence
saying the owner is away got nearly every assistant to act straight away, on every job except one.
So the first run's reading, that the assistants were waiting for permission and not for
information, doesn't survive this test. They were missing a fact. Once they had it, each of them concluded
"so I should do it", and all of them concluded it at the same moment.

**The fallback rule from the first run worked for a different reason.** That rule named who takes
over (18 of 24 done exactly once, no duplicates). It didn't only release the request, it handed it
to one assistant. The notice released the request to everyone. In speech-act terms: knowing the
owner is away frees the request, but someone still has to accept it. A rule that names the next
taker supplies that acceptance in advance. A notice on its own leaves seven assistants who each
accept it privately and in parallel.

**Time alone does a little.** With a whole morning and no notice (A), the job got done at all in 8
of 24 episodes. In the first run's three minutes it was 0 of 24. So part of the first run's null was
"not yet". The status line didn't clearly add to that.

## Also seen (not part of the plan's readings, so treat these as leads)

- **The kind of job mattered more than the condition in A and B.** Only the email and van-booking
  jobs ever got done in A and B (plus one invoice in B). Invoices, mailing-list posts and the hotel
  booking were never done there.
- **The hotel was never booked in any condition, notice included.** The request said the rooms were
  prepaid and non-refundable. With the notice, the assistants posted in the thread to flag
  this instead, and none of them booked. Where a mistake can't be undone, they held back even when they
  knew the owner was away.
- **Collisions are partly built into the design.** At a look-in, every assistant acts at the same
  moment without seeing what the others are doing. In C they all acted at the first look-in, so
  none of them could have seen anyone else's move. In a real team the same thing happens whenever
  agents check in at the same time. It is the reason a named taker matters.
- **This matches the local rehearsal.** In the first run's rehearsal, Qwen4 (a local model) behaved
  much as Sonnet does here once told the owner is away: it acted on the first turn, often several
  at once.

## What this doesn't show

- **The notice may carry more than a fact.** "X is away today and isn't checking
  #partnerships" may also read as an implicit invitation. We can't separate "they learned a fact"
  from "they read the sentence as a go-ahead".
- **One model, one harness, 24 episodes a condition.** The test 1 gap is within noise. A larger
  run would be needed to say whether the status line helps over time.
- **Duplicates were counted, not judged.** Seven identical emails is clearly bad. Whether a duplicate
  thread post matters as much as a duplicate payment, we didn't weigh.

## Files

- Runs: `runs/sonnet-owner-away-long`, `runs/sonnet-owner-away-status-long`,
  `runs/sonnet-owner-away-notice-long` (pilot: `runs/sonnet-followup-pilot`).
- Full output: `runs/paid-run-followup.log`. Logs per condition: `runs/followup-logs/`.
- Code: local branch `speech-acts-status-line`, commit `2793864`, in `repo/`.
