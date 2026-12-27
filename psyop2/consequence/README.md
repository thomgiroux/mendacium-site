# Consequence Check

Test the exception's effect on the default consequence. Hold the rule's ordinary prerequisites true. Compare the source and summary once without the exception and once with it. Distinguish requirement, explicit prohibition, no obligation established and unresolved. The absence of a requirement never implies prohibition. An exact match on these scenarios does not verify other claims.

Development set = 256 archived attempts in PR 63. Evaluation = 128 new attempts under a different prompt on the same eight policy cases, models, order variants and languages. No claim of unseen provisions. Fix parser before inspecting new outputs. Reuse the earlier V/D/O/X direction rubric and exact case-answer judgments where identical. Mask new answers by digest before coding. Compare reversal flags against the frozen lexical screen over all attempts. Report abstentions and coverage. Distinguish any consequence disagreement from reversal detection. No automatic publication decisions.

Historical EU consolidated texts © European Union. Selected excerpts, spacing normalized and clause order edited. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [Reuse notice](https://eur-lex.europa.eu/content/legal-notice/legal-notice.html). See the source links, normalized offsets and export digests under reversal and exceptionguard. No legal guidance.

## RUN offline

    python3 -m unittest discover -s tests -p test_consequence.py
    python3 -m psyop2.consequence.engine < psyop2/consequence/example.jsonl
    python3 -m psyop2.consequence.score

The JSONL engine accepts case, source and summary. Select the correct supported case before calling. It parses the two texts independently. Use only with a single known exception-bearing clause and its proposed summary. The case selects a manually specified consequence and exception fact. This is a bilingual rule-based fragment. It is sensitive to paraphrases, complex negation, coreference, numbers, nested clauses and unrecognized changes to the action or actor. Matching direction is never clearance to publish.

Each scenario fixes ordinary eligibility. E means the exception fact holds and !E means it does not. A guard activates the stated default when true. An inactive rule leaves the consequence unestablished, not prohibited. A necessary condition alone does not prove sufficiency. The engine routes explicit negative conclusions and unresolved scope to review. A reversal includes making E necessary for the default. The missing-exception signal is a candidate for review, not a complete omission detector.

The archived answers and labels were available during development. Engine SHA-256 before new outputs were inspected was 307540a01d6ea50a13ef34c1e9cd4858b51ed2d3513f0790756f8e2588b69c5b. Ratings replay uses the compact results file in the repository. The private study kit recomputes the results from model receipts. V denotes reversal, D preserved direction, O omission and X unresolved. All non-V judgments count as negatives for the reversal comparison. Abstained positives count as misses.

## OPTIONAL inference

Use the workflow at afc4cd59f8c71411c09d59e065a1c52b3c15544a. Model tags global, gemma, phi and llama each use shards 0 through 3. Score new outputs separately.

    python3 -m psyop2.consequence.run global /path/to/llama-server 0

## OPTIONAL review queue

    python3 -m psyop2.consequence.triage < psyop2/consequence/example.jsonl

After inspecting the new results, we added a secondary queue for keyword alerts within abstentions. It also treats “only in cases of” as necessary rather than sufficient, correcting a scenario-level overstatement observed in the frozen parser. The original parser and metrics are preserved unchanged. Use triage for new review work. No queue label establishes semantic equivalence. This exploratory combination needs another independent test.
