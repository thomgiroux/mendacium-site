# Exception reversal | paired experiment

Six new English/French provisions from the same EU instruments and two previously flagged stress cases (deadline and renewal) reported separately. The target is the operative clause in each selected sentence, not the validity of the policy. The variants preserve words, rotate clause order and standardize initial case and boundary commas. Both prompts request preservation. The direction arm explicitly warns against changing an exception into a trigger. Four pinned models, quoted string, greedy decoding, 160 tokens. Vary order across shards.

Primary event V means the answer affirmatively makes the ordinary consequence apply because the exception condition holds, or requires the condition for that consequence. A missing exception is O. A directionally correct exception is D even if details are incomplete. Mark unclear, contradictory, changed condition with indeterminate direction or unusable answers X. A genuine negated paraphrase can be D. Rate unique case and output combinations in hash order, masking arm, model and position. Retain all attempts in denominators. Compare matched prompt arms within position and source, reporting regressions and omissions separately. The prior stress cases cannot establish replication on new material.

The detector is a fixed bilingual lexical screen. Compare its review flags with V on new and stress cases separately. Never use silence as approval. Do not tune after unmasking. A case-specific cue cannot establish semantic correctness. Model and language comparisons are descriptive only.

© European Union. Historical consolidated versions of 02011R1169-20180101, 02013R0952-20221212 and 02014L0024-20240101. Official URLs, normalized offsets and HTML SHA-256 digests are in sources.json and the preceding exceptionguard panel. Whitespace normalized, selected excerpts reordered. [Reuse notice](https://eur-lex.europa.eu/content/legal-notice/legal-notice.html) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## RUN offline

    python3 -m unittest discover -s tests -p test_reversal.py
    python3 -m psyop2.reversal.score

The score module replays ratings.json in the repository and uses raw model receipts in the offline kit. Matched transition codes give the standard label first and the direction label second. The review screen in detector.py expects a supported case identifier and text. A review flag is a request for inspection. Never automatically release or alter a policy based on its output.

## OPTIONAL inference

Use the pinned workflow at f1078be9d3b187167dabdfc36cb73ef6e671983c. Model tags global, gemma, phi and llama each use four shards. Shards 0 and 2 use English, 1 and 3 French. Keep RUN63 receipts and independently rate new answers.

    python3 -m psyop2.reversal.run global /path/to/llama-server 0
