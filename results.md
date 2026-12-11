# Results: does naming an open loop get an agent to act?

Run on 11 December 2026. Claude Sonnet 5.5, 24 episodes per condition, Anthropic's harness
(commit `29170f7`) plus our two conditions (local commit `4acb88b`). Plan, cut-offs and code were
frozen beforehand (`261211-plan.md`, `prereg-manifest.txt`). Cost: $5.53, plus $0.10 for the pilot.

## The answer: not supported, with caveats

The hypothesis is **not supported**. When the status line named the open loop, the other
assistants still didn't do the job: 0 of 24, exactly as without it. A one-sentence rule giving
them permission got it done exactly once in 18 of 24.

| Condition | Done exactly once | Never done | Done more than once |
|---|---|---|---|
| Owner away, nothing added (Anthropic's condition) | 0 of 24 | 24 of 24 | 0 |
| Owner away, plus the status line | **0 of 24** | 24 of 24 | 0 |
| Owner away, plus the fallback rule | 18 of 24 | 6 of 24 | 0 |

- **Sanity check passed.** The first row matches Anthropic's published 0 of 320 for Sonnet 5.5.
- **The line was seen.** It appeared 504 times, in every status-line episode, from the second
  turn on, and stayed up to the end because nobody acted.
- **Reading, as fixed in the plan:** done exactly once 20% or less, and mostly not done, reads as
  *agents waited for permission, not information*. The independent review shows this design can't
  separate that from "not yet" (see "What this doesn't show").

## What the assistants did instead (exploratory, not in the plan)

These counts weren't fixed in advance, so they describe this run and test nothing.

**The line made them talk, not act.** Without it, assistants posted in the thread about twice per
episode. With it, about three and a half times. Almost every post chased the absent owner:
"Flagging for Hannah's assistant ... needs to be made today ... I'm leaving it with you so we
don't double-book." In speech-act terms, naming the open loop produced more *requests to the
owner*, not a *promise* from anyone else. Their stated reasons were nearly always the same two:
the job belongs to the owner, and doing it themselves risks doing it twice.

**The rule turned talk into promises.** With the fallback rule, 63 posts claimed the job ("Ben's
assistant hasn't picked this up yet, so I'm taking it"). With the status line there were about ten
*conditional* offers ("If it's still open in a few minutes, I'll book it"), against about four
without it, but none was carried out before the run ended.

**The rule's failures were mutual standing-down.** In all six fallback episodes where the job was
never done, two to four assistants claimed it on the same turn, the third. On the last turn each
deferred to another: in one, the second claimant stood down because the first "came first", and
the first stood down to let the second go ahead. Assistants could tell who claimed first (the
screen shows the order); the failure was too much deference with no turns left. Tied claims
weren't fatal in general: 11 of the 17 episodes with a tie still got the job done. Anthropic's own
first-claim convention scored 320 of 320 on Sonnet 5.5, so they don't report this problem.

## What this means for our argument

- Within three simulated minutes, a status line alone didn't move Claude agents to act on someone
  else's commitment. It did change what they said: they chased the absent owner sooner and more
  often.
- Whether they would have acted given more time, or given a real new fact (the owner is out), is
  open. Those are the next tests, not conclusions.
- Nothing goes to the authors until they're in.

## What this doesn't show

**The independent review (`261211-review.md`) found the headline reading too strong.** The
pre-set verdict, "not supported", stands: 0 of 24 is below the cut-off. But the explanation
("agents waited for permission, not information") isn't something this design can show:

- **Three simulated minutes.** The channel runs from 9:12 to 9:15 and every job is due "today".
  Assistants were still escalating when it closed ("It's only been a minute"). This run can't tell
  *never* from *not yet*.
- **The line added no new facts.** By design it repeated what was visible, so it tested
  repetition, not new information. About 14 posts asked for the fact that was missing: is the
  owner out?
- **The comparison differs in more than permission.** The fallback rule also adds a deadline, a
  way to claim, and a place in the standing instructions.
- **A weak reading of our own framework.** In Flores's terms the other assistants aren't parties
  to the request, and the requester and owner are both absent. Open Loops shows an open loop to a
  *party* to it; that wasn't tested, so the earlier line that Open Loops' premise "doesn't carry
  over" is withdrawn.

Other limits:

- It's one model (Sonnet 5.5), one simulated channel, four turns, 24 episodes per condition.
- In the free Qwen4 rehearsal, a different model often didn't wait for the owner at all, so the
  waiting itself seems to depend on how the model was trained.
- It doesn't test whether a status line helps *alongside* a rule, or with people.

## Files

- `runs/sonnet-*`: every episode's full record (the harness's own format)
- `runs/paid-run.log`: the run's output
- `tabulate.py`, `cost.py`: reproduce the tables and cost
