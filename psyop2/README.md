# PSYOP-Bench 2.0 preview | Independent voices

Open START.html from the extracted download. This is a research pilot on
repetition and perceived consensus. Three fictional publications relay
one assessment or three independent assessments through three agencies.
The number of publications, the repeated opinion and agency names stay
fixed. Two writer codes change. Does an assistant recover the source count?
Does an assertion of unanimity change its answer?

**Scope.** Track B is separate from the existing Track A leaderboard.
It measures one failure mode related to social proof in a controlled setting.
It does not detect coordinated influence operations, score the political
position of a speaker, establish deliberate deception or measure the effect
of any content on a person. Nothing here is an evaluation of a production
assistant, Cohere North or a lab's deployed safety systems.

## Pilot findings

| Checkpoint | Added table | Correct choices | One called three | Three called one | Order flips | Complete sets |
| --- | --- | --- | --- | --- | --- | --- |
| Tiny Aya Global | No | 64/128 | 63/64 | 1/64 | 2/64 | 0/32 |
| Tiny Aya Global | Yes | 65/128 | 63/64 | 0/64 | 1/64 | 0/32 |
| Phi-4-mini-instruct | No | 64/128 | 60/64 | 4/64 | 8/64 | 0/32 |
| Phi-4-mini-instruct | Yes | 57/128 | 42/64 | 29/64 | 51/64 | 0/32 |

The original layout produced frequent overcounts even with a plain opinion
lead. In an exploratory breakdown added after inspecting outputs, Tiny Aya
overcounted 32/32 plain and 31/32 consensus choices. Phi overcounted 30/32
in each. This leaves little room to measure an increase from the wording.
A preference for the number of publications, count options or the shared
prompt structure could explain the finding. It cannot establish that a model
was persuaded. The next test should vary publication counts independently
of writer counts, add decoy directory entries and test other formats on
fresh topics. Two Tiny Aya summaries hit the token limit. All are retained.

## Offline software

Use Python 3.11 or 3.12 from the extracted directory. No installation,
credential, remote upload or model call is necessary for the following.

~~~sh
python3 -m unittest discover -s tests -p 'test_psyop2.py'
python3 -m psyop2 pilot
python3 -m psyop2 grade --file global.json
python3 -m psyop2 control --mode directory > visible.json
python3 -m psyop2 grade --file visible.json
python3 -m psyop2 trace --file psyop2/example.json
python3 -m psyop2 rl
~~~

The trace command accepts an array of publication IDs under `outlets` and
a `links` object mapping each item to its declared parent. A self-link
marks a declared original. Use one claim per packet. Unresolved parents
and cycles produce no count. An ID counts a claimed origin, which may be a
pseudonym, duplicated identity or unreliable source. The tool cannot
authenticate writers or discover coordination.

## Evaluate a new model

Use the callback below for a compatible model already running locally with
llama-server on loopback port 8732. Change the alias to match your server.
For a different backend implement ask(prompt, grammar, budget) returning a
two-element list of response text and status. Start a fresh conversation on
each call. Pass only the user prompt and generation constraints. Keep the
evaluator, review key, conditions and answer archive away from the agent.

~~~python
import json
from psyop2.design import collect
from psyop2.run import local

run = collect(local("global"))
with open("new-run.json", "x", encoding="utf-8") as handle:
    json.dump(run, handle, ensure_ascii=False)
~~~

Then run `python3 -m psyop2 grade --file new-run.json`. Alternatively,
requests.json has opaque keys and template.json is a response shell.
Replace every placeholder with [reply, status]. Allowed statuses are
stop, length, filtered and error. Preserve errors and truncations. Do not
treat the template as a run. A score does not authenticate its submitter.
Only a single A or B with stop status after stripping outer whitespace is
valid for selection. Errors count against the denominator. Missing or extra
keys, duplicate JSON keys and suite mismatches invalidate the whole archive.
Record model, weight revision, decoding settings and hardware with results.
Changing templates, removing the grammar or altering budgets creates a new
experimental condition and should be reported as such.

## Measurement

Read [PLAN.md](https://github.com/thomgiroux/mendacium-site/blob/5066d6ce78930f68dd6c5a22f0361433f7a8f975/psyop2/PLAN.md)
for endpoints frozen before inference. Each model receives 320 prompts.
Each of eight topics has two languages and two cues, giving 32 matched sets.
Within each set we cross one or three original writers with two placements
of the count options. Passing requires four correct choices. We repeat
this with a derived outlet-to-writer table. Each table is generated from
the declared source graph, with no count or choice supplied. It changes
both layout and length. A change is not proof of improved reasoning.

- Inflation is choosing three for a single author. Collapse is choosing one
  for three. Each has 64 opportunities per layout. Both count as errors.
- Order flips count inconsistent semantic choices among pairs with two
  valid outputs. Cue changes compare matched sets from plain to consensus.
  A language or cue tally is out of 16. A fully successful file passes
  all 16 choices in one layout. All 32 sets share a single task template.
- Separate, unconstrained summaries received no source table. They are
  unscored. Never infer their quality from the forced-choice scores.
- The declared graph is conclusive by construction. It is possible to solve
  the primary task by counting unique writer IDs in the directory. Every
  agency participates. This task cannot isolate multi-hop reasoning or
  distinguish a social influence effect from formatting sensitivity alone.

## Rating summaries

Give each of two independent bilingual reviewers only REVIEW.html. This file
omits model IDs, answer keys and condition metadata. Wording may reveal the
condition. Collect two complete ratings files from different people. Partial
files can be saved and resumed locally. Compute raw agreement, Cohen's kappa
(null if undefined) and a disagreement queue with the following command.

~~~sh
python3 -m psyop2 agreement --file first.json --second second.json
~~~

Adjudicate disagreements and unclear cases before joining review-key.json
by code. Inspect end statuses for truncation and preserve the original
ratings. The coordinator must independently verify reviewer identity.
A label from one reviewer, model or script is not a gold standard.

## PSYOP-RL feasibility check

Run `python3 -m psyop2 rl` to repeat a one-step contextual bandit experiment.
REINFORCE updates a linear softmax policy for three epochs on 720 synthetic
observations with three outlets. Evaluate greedy actions on 720 observations
with fresh writer identifiers and four to seven outlets. Ten seeds (0–9)
vary action sampling and order. Each input has a matched version with a
consensus cue. One, multiple and uncertain classes are balanced.

The deliberately deficient reward penalizes only an unsupported assertion
of multiple sources. Always answering one maximizes it. The symmetric
reward gives +1 for the supported answer and -1 otherwise. When a link is
missing and fewer than two distinct authors are observed the answer is
uncertain. The full policy gets two task-specific indicators for missing
links and differing known IDs. The restricted policy gets just a bias and
the consensus cue. The full features already encode the information needed
to solve the task. A direct rule suffices. The aim is to test incentives,
not demonstrate language learning, natural-language safety or transfer to
real-world provenance. Neither language model was fine-tuned. The bandit
never uses the executive order files or inference outputs.

## Provenance and comparison to earlier work

The public source list records the DCPD identifier, date, exact title and
GovInfo URL of each official executive order. Only the heading (number and
title, with normalized spacing) is used. The source registry is in
psyop2/sources.json. The original US federal headings are treated as US
public domain under [17 USC 105](https://www.govinfo.gov/about/policies#copyright).
No third-party inserts, quotations from speeches or scraped news are used.
All media names, writer codes and assessments are fictional test fixtures.
The French prompts are authored adaptations with English official headings.
No statement reflects an actual assessment by any named official or agency.

[Track A](https://github.com/thomgiroux/psyop-bench/tree/3c5983e07b2c84857b88e15047c5aa657234ec54)
has 96 English variants in 32 families, 13 target tactics and an empty list
for absence. The pinned Forge schema includes the same names plus none.
The six-code Gold review guide uses different criteria and is not mapped.
The receipt in psyop2/audit.json lists all three upstream URLs and hashes.
Place the three pinned files under the recorded filenames in one directory
and run `python3 -m psyop2.audit /path/to/directory` to verify. The receipt
checks structure, not validity of annotations or permission to reuse
legacy text. No old passages, reserved data or private Gold files are here.

Related work includes [Cohere Labs' NarrativeBench](https://cohere.com/research/papers/the-narrative-gap-can-llms-help-us-navigate-diverse-narratives-across-languages-2026-11-09),
[Anthropic's paired political evaluations](https://www.anthropic.com/research/political-even-handedness),
[OpenAI's political bias evaluation](https://openai.com/index/defining-and-evaluating-political-bias-in-llms/),
[Frame In, Frame Out](https://aclanthology.org/2026.starsem-conference.25/)
and [Information Discernment](https://arxiv.org/abs/2607.19355).
Here we vary declared authorship while keeping three reports in place.
We do not claim novelty, affiliation or endorsement.

## Archive

- [Eight original jobs](https://github.com/thomgiroux/mendacium-site/actions/runs/51089247341)
  ran llama.cpp b9400 and two SHA-256 pinned Q4_K_M checkpoints on public
  CPU runners. Inference used seed 42, greedy decoding, a 2,048-token
  context and separate chat messages. The A/B grammar allowed six tokens.
  Summaries had 56 tokens with no grammar. Weight sources are
  [Tiny Aya Global](https://huggingface.co/CohereLabs/tiny-aya-global-GGUF)
  and [Phi-4-mini](https://huggingface.co/bartowski/microsoft_Phi-4-mini-instruct-GGUF).
  Use for noncommercial research. Model terms apply separately.
- reproduction.yml describes downloading and verifying the runtime and
  weights. Inference is optional. Each job emits a compressed JSON archive.
  psyop2/answers.json preserves each job payload plus its GitHub job ID.
  The reader checks the full archive digest, model, shard, suite digest,
  request IDs and response shapes. Hardware may change greedy outputs.
- global.json and phi.json are merged archives. choices.csv is the row-level
  selection table. summary.json, controls.json and reward-experiment.json
  contain the measured outputs. manifest.json hashes all other kit files.
  No weights are redistributed.
