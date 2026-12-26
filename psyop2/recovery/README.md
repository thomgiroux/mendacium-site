# Mendacium | Semantic verification pilot

Open START.html for all 174 held edits. decisions.json covers all 256 attempts. Scores are null on unscored first-pass decisions. No publication is authorized by a recovery. This is an optional advisory tool. The existing default Guard remains unchanged.

## RUN offline with Python 3.11+

    python3 -m psyop2.recovery.score
    python3 -m unittest discover -s tests
    python3 -m psyop2.recovery.report

## OPTIONAL new texts on CPU

Install torch 2.8.0 CPU, transformers 4.55.4, sentencepiece and protobuf. The first call downloads the verifier revision in scores.json. Supply one JSON object per line with string fields source, draft and candidate plus optional finish (default stop).

    python3 -m psyop2.recovery.check < input.jsonl

For exact archived inputs use pairs() in infer.py and scorer(revision) with the pinned revision. Running infer.py directly discovers the latest revision for a separate experiment. The SHA-256 digest binds the 224 ordered unique pairs. Review outcomes and notes do not enter either decision rule.

## Interpretation

[Initial rule](https://github.com/thomgiroux/mendacium-site/tree/3f3d91d9cbc2b1c39fd67268a35179dd15429b30/psyop2/recovery) and [generation logs](https://github.com/thomgiroux/mendacium-site/actions/runs/51882653402). The original 160 attempts use five editors. The earlier 96 use three. Only factual corrections are included. See the original README files under psyop2/transfer and psyop2/correction where present, plus the archived panels for sources. All 256 are previously rated cases, not a fresh test.

The initial rule was fixed before inference but after prior labels existed. The second rule was explicitly fitted to these outcomes. After limiting expansion and vocabulary and checking sentence breaks, two unusable edits remained among nine released. Limits on draft support and first-person language removed both. Five of seven final recoveries were English Gemma edits. No independent validation, causal claim or general guarantee. Omitted qualifications, swapped roles and inherited errors can pass lexical and semantic checks. Test on untouched records before any deployment.
