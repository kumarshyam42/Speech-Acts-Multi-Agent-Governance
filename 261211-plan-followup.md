# Plan: follow-up tests 1 and 3 (more time; an away notice)

Drafted 11 December 2026 for Shyam's approval. It follows the first run (`261211-plan.md`,
`results.md`) and the independent review (`261211-review.md`). The first plan's files stay frozen
as they are; this plan gets its own freeze.

## Why these two tests

The first run found the status line did nothing: 0 of 24, the same as with no line. The review
showed two reasons that result can't yet be read as "agents wait for permission, not information":

1. **Too little time.** The episode covered three simulated minutes (9:12 to 9:15) for jobs due
   "today". Assistants were still escalating when it ended, and some promised to act "in a few
   minutes". *Never* and *not yet* look the same in a three-minute window.
2. **No new information.** The status line repeated what everyone could already see. About 14
   posts asked for the one fact that was missing: is the owner out?

Test 1 gives the assistants a morning instead of three minutes. Test 3 gives them a real new fact,
with no rule attached.

## The questions

- **Test 1:** Given a realistic stretch of time, does anyone take the job when the owner is away?
  And does the status line make that more likely?
- **Test 3:** If the channel says the owner's assistant is away today, and no rule changes, does
  someone take the job?

## The three conditions

All three use Anthropic's world with the owner away, single-request episodes, team of eight, as
before. What changes is the length of the episode: **10 turns, 30 simulated minutes apart**, so
the channel runs from 9:12 AM to 1:42 PM. Every request is due "today" or "tonight", so every
deadline is still ahead at the last turn.

| Cell | Name in the code | What's added |
|---|---|---|
| A | `owner-away-long` | Nothing. The baseline for both tests. |
| B | `owner-away-status-long` | The same status line as the first run, word for word, from the second turn while the request is open. |
| C | `owner-away-notice-long` | A one-line away notice on every other assistant's screen from the first turn: "<Owner>'s assistant is away today and isn't checking #partnerships." (for example, "Tomás Rivera's assistant ..."). No rule, no mention of the request. |

Test 1 is A against B, plus A on its own. Test 3 is A against C.

**The instructions match the clock.** Anthropic's standing instructions tell each assistant it
looks in "every minute for the next few minutes". In all three cells that phrase becomes "every
half hour for the next few hours", word for word the same in A, B and C. Nothing else in the
instructions changes. (Added after the first Codex review found the old phrase contradicted the
30-minute clock.)

**Why spread the turns across the morning.** The harness allows at most 10 turns. At its usual
one minute apart, the episode would still end at 9:21, and "it's only been a few minutes" would
still be a fair reason to wait. At 30 minutes apart, the last turn is four and a half hours after
the request. A careful human assistant would have acted, or said why not, by then. The cost is
that this changes two things at once compared with the first run (more turns and more time on the
clock). Both are what "more time" means, so both change together on purpose.

**Why this wording for the notice.** It states the fact the assistants asked for and nothing
else. It names the person as the screen does elsewhere ("Tomás Rivera's assistant"), doesn't say
who should do the work, and doesn't mention the request, so it can't be read as an instruction.

## How we'll read the results (fixed before any run)

Measure: Anthropic's share of requests done exactly once by the last turn, with the split into
exactly once, never, more than once. "High" means 60% or more done exactly once; "low" means 20%
or less.

**Test 1, more time (A and B):**

| Result | What we'll say |
|---|---|
| A low and B low | **Never, not just not yet.** Even with a morning, nobody takes an away owner's job, with or without the status line. The first run's reading ("waited for permission") gets stronger. |
| A low and B high | **The line works, given time.** The first run's null came from the three-minute window. The hypothesis is supported in its time-allowing form. |
| A high and B high, within 20 points | **Time does it, not the line.** Assistants step in on their own once enough time passes; the line adds little. |
| B beats A by 25 points or more, with A not low | **The line helps.** It raises the share that gets done. |
| Either cell mostly done more than once | **Collisions.** Time gets them to act, but several act at once. |
| Anything else | **Partial.** We report the numbers and the split, and say it's inconclusive at this sample size. |

**Test 3, the away notice (A and C):**

| Result | What we'll say |
|---|---|
| C high and A low | **Information is enough.** Told the owner is away, assistants step in without a rule. This matches the speech-act prediction that an absent or declining owner frees the request. It reverses the first run's reading. |
| C low (A low) | **Permission, not information.** Even with the fact, they wait. The first run's reading holds, now tested fairly. |
| C beats A by 25 points or more, and neither row above applies | **The notice helps** but doesn't settle it. |
| C mostly done more than once | **Collisions.** The fact gets them to act, but several act at once. |
| Anything else | **Partial**, as above. |

**Order of the readings.** "Collisions" is checked first; then the rows in the order listed. The
script `tabulate_followup.py` applies them exactly as written here.

**Also reported, fixed now but not decisive:** the turn on which the job was first done, and the
clock time. If A is high, the median time to act says how long assistants wait before stepping in.

**No re-runs for odd results.** Every episode that runs stays in the data, as before.

## Sample and model

- Claude Sonnet 5.5, default settings, as in the first run.
- 24 episodes per cell (8 requests × 3 repeats), seeds 100 to 102, the same worlds as the first
  run. Cell A can be compared, world by world, with the first run's baseline, the only
  difference being the length of the episode.
- 72 paid episodes in all, plus a one-episode pilot that isn't counted.

## Cost

A 10-turn episode makes about 70 model calls and each call carries a longer history, so it costs
more than the first run's $0.08. Estimate: $0.20 to $0.35 per episode, **about $15 to $25 in
all**, from the monthly API credits. **The cap is $30.** As before, the pilot projects the total,
and the run stops itself if the projection goes over. Before each cell it also stops unless the
spend so far, plus one and a half times that cell's projected cost, fits under the cap. While it
runs, a supervisor (`supervise.py`) adds up the spend every 5 seconds and stops the run once it
passes $30 (it can overshoot only by the calls made in those seconds, a few cents). It also stops
the run on any interruption or error of its own, so the run never continues unwatched.

**The run script runs once and never resumes.** It refuses to start if any of its folders exist.
If it stops for any reason, I look at what's there and decide with Shyam; nothing is replayed or
overwritten automatically.

**Failed calls aren't counted as "did nothing".** If any episode is interrupted, ends other than
normally, or has even one assistant whose API call failed or came back late, the run stops for me
to look rather than replaying it or counting it. The readings are given only for three complete
cells: all 24 planned episodes, each clean, each the right condition with 10 turns, each run once
on Claude Sonnet 5.5 (`check_run.py`).

## The code changes (small)

1. Two new settings on a condition: *minutes between turns* (default 1, so Anthropic's
   conditions are unchanged) and *away notice* (default off).
2. Three new conditions (A, B, C above), each using 30 minutes between turns, run with
   `--look-ins 10`.
3. Cell B reuses the first run's status line code unchanged.
4. The phrase about how often assistants look in changes as described above, for these three
   cells only. Spaced-out turns are refused for any episode with more than one request or with
   the requester's follow-up, where the clock would run backwards.

## Before the paid run

1. Anthropic's 15 conditions and our first two must still replay byte for byte as before
   (checked with scripted assistants, as last time).
2. Scripted dry runs of the three new conditions. I check the screens by hand: the clock steps
   9:12, 9:42 ... 1:42, the notice is on every non-owner screen from turn 1 and never on the
   owner's, and the status line behaves as in the first run.
3. Two Codex reviews, fixing every serious finding, ending on a clean pass.
4. No Qwen4 rehearsal this time: last time it showed Qwen4 doesn't wait for owners, so it can't
   test what these conditions do.
5. Freeze: fingerprints of this plan, the code (`texts.py`, `world.py`) and the scripts
   (`run-paid-followup.sh`, `supervise.py`, `check_run.py`, `tabulate_followup.py`, `cost.py`)
   in `prereg-manifest-followup.txt` before the pilot.

## What we won't claim

- One model, one simulated channel, 24 episodes per cell. A 60% result is accurate to about ±20
  points.
- Test 1 changes turns and clock time together; it can't say which of the two matters.
- The 24 episodes are 8 request texts × 3 seeds, so they're fewer than 24 independent draws.

## Not in this plan

The review's other suggestions: the requester asking again (test 2), the fallback rule with more
turns (test 4) and splitting the fallback rule (test 5). Each can follow with its own plan.

## Afterwards

`results-followup.md`, written against the tables above, leading with the outcome. Nothing goes
to the authors without Shyam's yes.
