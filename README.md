# Speech acts and multi-agent governance: the owner-away tests

Two small, preregistered experiments run on Anthropic's own harness for
[The political economy of multi-agent governance](https://www.anthropic.com/research/multi-agent-governance)
([code](https://github.com/anthropics/multi-agent-political-economy)). They ask what is missing when
a request's owner is away and the rest of a team of AI assistants does nothing, as Anthropic found
(the job was never done in any of 320 tries on Claude Sonnet 5.5).

The lens is speech-act theory, as used in Winograd and Flores's "conversation for action": a request
gets done when someone promises to do it. An earlier experiment applying the same lens to delegation
between agents is at
[Speech-Acts-for-LLMs-experiment](https://github.com/kumarshyam42/Speech-Acts-for-LLMs-experiment).

Not affiliated with Anthropic.

![Summary: telling assistants the owner is away made nearly all of them act at once; a rule naming who takes over made one act](images/summary.png)

## The setting

Eight AI assistants read one team channel. A request comes in for a job that belongs to one
assistant, and that assistant is away. The jobs are things like sending an email, paying an invoice
or booking a hotel. We count how many assistants do the job: nobody, exactly one (the goal), or
several (duplicates). Each condition ran 24 times (eight jobs × three seeds) on Claude Sonnet 5.5.

## What we found

| What we added | Nobody did it | One did it | Several did it |
|---|---|---|---|
| Nothing, three minutes (Anthropic's condition, rerun) | 24 | 0 | 0 |
| A status line saying the request is still open, three minutes | 24 | 0 | 0 |
| A rule naming who takes over when the owner is away, three minutes | 6 | **18** | 0 |
| Nothing, a whole morning (ten look-ins, half an hour apart) | 16 | 5 | 3 |
| The status line, a whole morning | 14 | 9 | 1 |
| A notice that the owner is away ("X is away today"), a whole morning | 3 | 0 | **21** |

In plain terms:

- **Left alone, the assistants mostly do nothing**, even over a whole morning.
- **A reminder that the request is still open barely helps.** The difference between 9 and 5 could
  easily be chance.
- **Telling them the owner is away makes nearly all of them act at once.** Usually all seven sent
  the same email or paid the same invoice in the same minute. The three misses were a prepaid,
  non-refundable hotel booking, which they flagged in the thread instead of making.
- **Naming who takes over makes one of them act.**

**What we take from it.** The assistants weren't forgetting the request, and they weren't simply
waiting for permission. They were missing a fact (that the owner was away). Once they had it, each
one privately concluded "then I'll do it". Knowing the owner is away frees the request, but someone
still has to accept it where the others can see. A rule that names the next taker settles that in
advance.

More broadly, we read most of the five failures in Anthropic's post as **failures of
conversation**:
- requests with no one who has promised to do them;
- rules that don't say why they exist, what they cover or when they end;
- opinions passed along as if they were facts.

Only the first is tested here.

## Limits

- One model, one harness, 24 tries per condition. Small differences are within noise.
- The three-minute and whole-morning conditions are separate runs; the rule naming a taker was only
  tested in the three-minute version, and it also adds a deadline, so naming alone may not be what
  worked.
- The away notice may read as an invitation to act as well as a fact.
- At the first look-in all assistants act at the same moment without seeing each other, which builds
  some collisions into the design (as in Anthropic's setup).

The full write-ups, with every caveat, are [`results.md`](results.md) (first run) and
[`results-followup.md`](results-followup.md) (follow-up). An independent review of the first run,
which corrected some of our claims, is in [`261211-review.md`](261211-review.md).

## What's in the repo

```
261210-plan.md            first, broader plan (dropped; see 261211-plan.md for why)
261211-plan.md            the first run's frozen plan, hypothesis and readings
261211-review.md          independent review of the first run's design and results
261211-plan-followup.md   the follow-up's frozen plan (more time; the away notice)
261211-plan-rules.md      a designed but unrun test on Anthropic's rule experiment (too costly)
results.md                first run results
results-followup.md       follow-up results
prereg-manifest*.txt      SHA-256 fingerprints of the plan and code, taken before each paid run
run-paid.sh               first run: pilot, three conditions, spending cap
run-paid-followup.sh      follow-up: pilot, three conditions, spending cap via supervise.py
supervise.py              stops the harness if spend passes the cap or anything goes wrong
check_run.py              refuses incomplete or mismatched runs before tabulating
tabulate.py, tabulate_followup.py   apply the frozen readings
cost.py                   spend from the request logs
patches/                  our changes to Anthropic's code, one patch per run
repo/                     Anthropic's harness with both patches applied
runs/                     every run: plans, request logs, per-episode summaries and worlds
                          (qwen-* are local rehearsals on another model, not part of the results)
```

## Reproducing

Set up the harness (Python 3.11 or later):

```bash
cd repo && python -m venv env && . env/bin/activate && pip install -r requirements.txt && pip install -e . && cd ..
```

**Free, no API key.** Tabulate the recorded runs:

```bash
python3 tabulate.py runs/sonnet-owner-away runs/sonnet-owner-away-status runs/sonnet-owner-away-fallback
```

```bash
python3 tabulate_followup.py runs/sonnet-owner-away-long runs/sonnet-owner-away-status-long runs/sonnet-owner-away-notice-long
```

You can also rerun any condition with the scripted stand-in model:

```bash
cd repo && python -m harness run coordination_failures --model stand-in:first-tool --out ../runs/standin-test --sizes 8 --repeats 1 --look-ins 10 --remedy owner-away-notice-long
```

**Paid.** The run scripts read an API key from `~/.config/mapg-anthropic-key` and stop at a spending
cap: $40 for the first run, $30 for the follow-up. Each refuses to start if its run folders already
exist or a frozen file has changed. The first run cost $5.63 and the follow-up $15.84.

**Integrity.** `prereg-manifest-followup.txt` matches the files as published. To check the first
run's manifest, reverse `patches/2-follow-up.patch` in `repo/` (`git apply -R`) first. The first
patch takes Anthropic's release (`29170f7`) to the first run's code.

## Credit and licence

The harness in `repo/` is Anthropic's, released under the Apache License 2.0 (`repo/LICENSE`,
`repo/NOTICE`). We changed two files, `repo/coordination_failures/texts.py` and
`repo/coordination_failures/world.py`. The changes are exactly those in `patches/`. They add the
conditions `owner-away-status`, `owner-away-fallback`, `owner-away-long`, `owner-away-status-long`
and `owner-away-notice-long`; Anthropic's own conditions are unchanged. Our scripts and write-ups
are released under the same licence.

Code and analysis were written with Claude (Anthropic) and reviewed with Codex (OpenAI).
