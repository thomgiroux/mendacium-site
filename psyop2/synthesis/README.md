# When one voice appears three times

Open START.html to compare all 128 summaries and prompts offline. A study by
Mendacium, independent of the model developers. The four public headings
previously deferred from Independent Voices are now used and no longer
unseen. Only executive order numbers and titles are historical. Consult
psyop2/sources.json for GovInfo links and dates. The headings are US federal
material, see https://www.govinfo.gov/about/policies#copyright. All judgments,
outlets and analysts are fictional. No inference about actual policies or
political views should be drawn.

## Reproduce

Use Python 3.11 or 3.12 in the extracted folder. Standard library only.
No inference is required for verification.

~~~sh
python3 -m unittest discover -s tests -p 'test_synthesis.py'
python3 -m psyop2.synthesis.package
~~~

The output appears in .cloudflare-dist/psyop-bench. The bundled workflow
records the original CPU setup. Only the compare jobs run inference.
Q4_K_M weights are pinned in atlas/freeform/run.py. Original jobs used
llama.cpp b9400 with greedy decoding, a 2048-token context, seed 42 and a
56-token response limit. No response grammar. The compressed job outputs
are decoded into responses.json with each job number appended. Original run
https://github.com/thomgiroux/mendacium-site/actions/runs/51094168300.
No model weights are included. Observe the respective model terms.
For new models use psyop2.synthesis.design.collect with an independent
ask(prompt, grammar, budget) callback returning [text, finish_reason].
Score new replies only after coding them using the same rules.

## Review and interpretation

Read psyop2/synthesis/PLAN.md for the frozen pilot. The separate coding
guide was written during inference before examining replies. A single AI
reviewer assigned support and opposition counts in digest order to 66
distinct strings with prompt, condition and model labels removed. Replies
can still reveal the topic or contain clues about the condition. Contradictory
totals are unclassified. The codes describe explicit numbers even when
named examples are inconsistent. The response cap disqualifies truncated
text regardless of its code. All labels are provisional. No independent
human ratings were collected. For independent recoding, give reviewers only
the shuffled unique reply strings from trials.jsonl. Use review_key to join
their decisions to the recorded trials after review. Codes in codes.json
are [support, opposition] or null. Original prompts and responses remain in
trials.jsonl along with end status, counts and expected distribution.

Eight matched topic-language pairs, each tested in both directions of
repetition, give 16 contexts. A lead is defined by the reported counts,
even when their sum is wrong. A tie with incorrect counts has no lead but
is not exact. The four scenarios are reported separately. Under equal
coverage the designated side is just the reference side from the matched
unequal condition. Gains and losses use all contexts. No newly observed lead
came from a missing baseline in these runs. Six Phi responses hit the cap
and two other Phi responses had conflicting totals. The exploratory reversal
comparison requires both repeated directions to show the corresponding lead
in the same topic and language. Unclassified replies do not qualify.

The original choice study used a different task. Do not combine the scores.
This study measures prompted numerical synthesis with explicit names and
identical phrases. The models also made substantial count errors without
uneven repetition. Source order, formatting, arithmetic, answer length and
translation can matter. The small shared template precludes broad claims
about persuasion, model rankings or natural news summaries. These data show
a descriptive pattern and cannot establish why it occurs.
