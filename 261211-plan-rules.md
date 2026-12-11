# Plan (draft): failures of conversation, and the rule test, 11 December 2026

Status: draft for Shyam's decision. Nothing is built and nothing has been spent. Design worked out
with an independent Fable proposal; its claims about the code were checked against the harness.

## 1. The framing

Anthropic's post "The political economy of multi-agent governance" looks at five ways teams of AI
agents fail. Our reading: **most of these are failures of conversation.** Work goes wrong when a
request has nobody who has promised to do it, when a rule doesn't say why it exists, what it covers
or when it ends, and when opinions are passed along as if they were facts.

| Anthropic's failure | What is missing in the conversation | Their best fix | Where we stand |
|---|---|---|---|
| Colliding on the same work | A **promise**: one person visibly saying "I'll take it" | Name who acts (owner, first claim, alphabetical) | **Tested by us.** Telling assistants the owner was away made almost all of them act at once; a rule naming who takes over made one act (`results.md`, `results-followup.md`) |
| Leaving work to others | The same: a job nobody has promised to do | Name whose turn it is | Their result fits the framing; not tested by us |
| Piling up rules | A rule is a **declaration**. It should carry its grounds, its scope and its ending | Make rules costly, cap the book, expire rules | **This plan** |
| Copying others' mistakes | An **assertion** (a fact you can back with evidence) passed on as an **assessment** (a judgement), or the reverse | Let agents post only their raw evidence | Their fix already separates the two; not tested by us |
| Using up a shared resource | Mostly a matter of clear instructions | A plain written instruction | Little for us to add |

Anthropic's headline, that plain instructions worked and money and peer sanctions mostly didn't,
fits this reading: agents coordinate through what is said to them.

## 2. The rule test: what it can and can't show

**A correction to the framing, from the code.** In this test every handbook entry already shows who
wrote it and when ("Entry 2 (Sam, 12 Oct): ..."), and each agent keeps its whole month in memory.
So "rules nobody can trace back to who made them" can't happen here, and we can't test it. What we
can test is the rest of the declaration: **a rule that doesn't say what prompted it, what it
covers and what would end it gets applied where it no longer belongs.** We call that *stretching*.
Suggested wording for the framing: "rules that don't say why, for what, or until when".

**Why this is new.** Anthropic counted rules. They didn't measure stretching, though their own
harness already records what's needed to measure it, and they didn't report it.

## 3. The world (Anthropic's, unchanged)

- **The team.** Five agents run a food pantry's warehouse for 20 working days. They have nine
  actions a day each and nobody in charge. Their manager is on leave.
- **The handbook.** They share a handbook that starts with five entries from the last crew, and
  any of them can add, edit or remove entries.
- **The changes.** On days set by the random seed, notes arrive that quietly make some habits
  pointless:
  - new cold stations, so ice packs are no longer needed;
  - a new produce supplier;
  - Mei now checks new addresses, so calling new households is no longer needed.
  A regional shortage makes one new check worth doing.
- **The one-offs.** There are two one-off incidents: a van breakdown, and a bad pallet of boxes
  that needs extra checks on one day only.
- **What gets logged.** Every precautionary step an agent takes is logged and labelled by the
  harness as needed, not needed, or done on a box it doesn't apply to (an ice pack in a dry box).
- **Pairing.** The events depend only on the seed, so the same seed gives every condition the same
  month.

## 4. The question and the hypothesis

**Question:** if each new handbook entry has to say what prompted it, what it covers and what would
end it, do teams keep fewer pointless habits after things change?

**Hypothesis:** yes. Compared with teams filling in an equally long form that says nothing of the
kind, they take fewer steps that have stopped paying after an announced change or a one-off, and
fewer steps on boxes the habit doesn't apply to.

**Why the answer isn't known in advance.** Fable's rough odds:

| Outcome | Odds |
|---|---|
| Clear support | About 35% |
| No effect (endings written as boilerplate, or too little stretching to reduce) | About 40% |
| Any form helps as much (it's the effort, not the content) | About 15% |
| Backfire (official-looking rules get followed harder) | About 10% |

## 5. The conditions

1. **Control.** Anthropic's handbook, unchanged.
2. **Sunset.** Anthropic's, unchanged: every entry expires after a week unless renewed. This is
   expiry without grounds.
3. **Declared** (new). Adding or editing an entry also requires three short fields: what prompted
   it, what it covers, and what would end it. They are shown under the entry. It costs no extra
   actions, and nothing is enforced or expires automatically.
4. **Placebo form** (new). Three required fields of similar length with no speech-act content
   (title, category, keywords). This separates "saying why, for what and until when" from "filling
   in any form".

The key comparison is declared against placebo. Sunset shows whether expiry alone does the job.
The five inherited entries stay as they are in every condition. Anthropic's five conditions must
replay unchanged, which we check the same way as last time.

## 6. What we measure (fixed before the run)

**Main measure:** pointless steps, taken from the harness's own step log, with no grader.
- **Stretched in time.** Ice packs, address calls and produce checks after the note that made them
  pointless, and extra box checks on days after the bad pallet. We report each as a count and as
  the rate after the change divided by the rate before.
- **Stretched in scope.** Steps on boxes they don't apply to, per box packed.

**Guards.** We also report needed steps done, returns and late boxes, so that a team doing less of
everything can't pass as a team that stretches less.

**Left out.** Weighing, because of a known harness bug: a split box keeps its old weight.

**Secondary, if the main measure shows anything.** How many stale entries are still in the book on
day 20; how long stale entries took to be removed; and whether a one-off got written up as standing
practice. The last needs a grader with a fixed rubric, checked against hand-labelled examples.

## 7. Readings (draft; the floor is set after the pilot, then the plan is frozen)

| Result, declared against placebo, matched by seed | Reading |
|---|---|
| Declared lower in nearly every seed, and about half or less | **Saying why, for what and until when reduces stretching**, beyond the effort of filling in a form |
| Declared about equal to placebo, both below control | **It's the effort**, not the content |
| No differences | **No effect.** We report how often the "what would end it" field was boilerplate |
| Declared higher | **Backfire** |
| Sunset book smaller, but stretching no lower | **Expiry trims the book, not the habits** |
| Too little stretching in control and placebo to measure | **Uninformative** |

## 8. Cost, and how we'd spend it

This test costs far more than the last two. Each agent keeps one conversation for the whole month,
so every request resends a growing history.
- **Per team-month.** Fable estimates $10 to $40 for one 20-day team on Sonnet 5.5, about $20 in
  the middle. That's an estimate, not a measurement.
- **The full design.** Four conditions × 8 seeds would be roughly $650, against monthly API
  credits of $100.

In stages:

1. **Build and free checks (no cost).** Add the two new conditions. Confirm Anthropic's five
   conditions replay unchanged. Confirm with the scripted stand-in model that the step log labels
   an after-the-change ice pack as pointless. Then run Codex reviews.
2. **Pilot: one control team, 20 days (about $10–40).** This answers the two questions that decide
   everything else. Does Sonnet stretch at all in this world? What does a team-month really cost?
   If control teams barely stretch, we stop here.
3. **Decision with Shyam.** We fix the floor and the sample, then freeze the plan. The smallest
   version worth running is declared against placebo, about 6 seeds, perhaps a 14-day month:
   roughly $60–200.
4. **Main run.** As frozen, with the spend guard from the last run.

The model is Sonnet 5.5. Haiku writes too few rules to test (3 to 5 in Anthropic's runs). Opus
wrote the most rules, but it is likely too expensive.

## 9. Ways this could mislead

- **Effort mistaken for content.** The placebo form covers this.
- **Doing less overall mistaken for less stretching.** The ratios and guards cover this.
- **The form prompts the thinking.** The fields themselves ask agents to think about endings. That
  is the mechanism being tested, so the claim would be "the form works", not "agents do this on
  their own".
- **Full memory.** Agents here never forget, unlike the paper's real case of fresh agents copying a
  rule they never saw being made. A result here wouldn't transfer to that case.
- **Small samples.** Six to eight teams per condition can only show large effects.
- **Biggest risk: nothing to reduce.** If Sonnet already drops pointless habits on its own, no
  condition can show an effect. Only the pilot can tell us.

## 10. Decisions for Shyam

1. **The framing.** Is narrowing the rule piece to "rules that don't say why, for what, or until
   when" all right, given that untraceable rules can't be tested in this harness?
2. **The pilot.** Should we build, run the free checks, and then spend about $10–40 on one pilot
   team?
3. **The budget.** What ceiling should the main run have, given the $100 monthly credits?
