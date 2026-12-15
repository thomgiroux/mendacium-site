# When does semantic field linking improve evidence verification?

Mendacium Proof v0.2 · Reproducible synthetic study · December 2026

## Abstract

A small encoder can improve coverage when policy fields appear under unfamiliar names. On 240 combined-shift documents, MiniLM L6 with lexical overrides answered 191 correctly against 64 for a lexical matcher that always abstained. That baseline collapse limits the comparison. A second experiment used a stronger synonym dictionary and mixed vocabulary across six other domains. Adding L6 improved accuracy from 153/288 to 202/288, with 49 paired wins and no losses. Yet only 86/288 hybrid field vectors were exact. One false approval in the first experiment survived certificate verification. These experiments support using embeddings to propose evidence links for inspection. They do not establish the truth of those links or safety for consequential decisions.

## Research question and prior work

Proof v0.1 used an exact sentence grammar. Recovery alone matched its model pipeline and the grammar rejected all 24 paraphrase stress examples. We ask whether changing only the field linker improves a common recovery and decision system. Scores across the two releases are not directly comparable.

* [FEVER](https://arxiv.org/abs/1803.05355) separates evidence retrieval from supported, refuted and insufficient evidence judgments. Here the referent is a synthetic register, and conflicts at equal authority make an individual reading unknown. We do not test open-world factuality.
* [MultiNLI](https://arxiv.org/abs/1704.05426) tests entailment across genres. Semantic similarity can remain high under negation or reversal. We use [Sentence-BERT](https://arxiv.org/abs/1908.10084) style retrieval and explicit qualification screens. Neither encoder is an entailment judge. This leaves scope, units, modality and corrections as important failure modes.
* [Logic-LM](https://arxiv.org/abs/2305.12295) translates language into a solver representation with refinement. [SatLM](https://arxiv.org/abs/2305.09656) separates declarative specifications from solving. Our much smaller symbolic language permits exhaustive verification of every unknown assignment. Its correctness is conditional on the field mapping and input policy. No general theorem about natural language follows.
* [WordNet](https://wordnet.princeton.edu/) provides an independent deterministic synonym baseline. [Ed25519](https://www.rfc-editor.org/rfc/rfc8032) authenticates an issuer's message under a trusted key. It has no entailment semantics.

The contribution assessed here is a matched comparison with reproducible evidence traces and explicit failure boundaries. We make no priority claim.

## Protocol and estimand

The [frozen protocol](https://github.com/thomgiroux/mendacium-site/tree/c2cf885/proof/semantic) precedes scoring. Development used a disjoint seed range. In an early 80-case pilot, excluded measurements sometimes became evidence for the nearest field. L6 scored 88.75% against 96.25% lexical. Giving every linker an explicit distractor class eliminated this pilot failure. After adding uncertain referents and inline corrections, all arms scored 92/96 on the final development set. These design iterations are excluded from the main results.

Each of 240 seeds yields five conditions. Four registers cover weather, visitor services, electronics and publishing. Twelve conditions include direct reports, paraphrases, negation, approximation, inconsistent numbers, disputed peers, omissions, missing and disputed records with amendments, tentative language, ambiguous referents and inline corrections. Fixed-unit integers and equivalent expressions are stipulated by the generator. Some phrases would be ambiguous outside these registers. The generator draws readings and limits before writing lines, then enumerates completions of missing evidence to score the policy. Encoders receive no gold, case index or scenario name.

The reference uses familiar language and all/any rules. Test-only layouts use Q&A or pipe rows. Test-only terms include an entire alternative expression for each measurement. The reserved policy requires two of three votes. Joint cases combine all shifts. These are author-designed holdouts, not externally blinded data. Only the within-document system comparisons are fully matched. Changing layout can also change row order and nuisance values through renderer randomness. The policy branch consumes a different random stream, so cross-stratum changes cannot be attributed solely to policy. Gold remains identical within reference/layout pairs. Seeds repeat domains and language, and 1,200 renderings are not 1,200 independent populations.

### Matched systems

Every linker receives the same document, policy, labels and one optional archive read. No sentence form is required for matching. The lexical arm uses canonical and development aliases, normalized phrase containment and character trigram Jaccard similarity. The neural linkers encode normalized lines and canonical labels with CPU ONNX, attention-masked mean pooling and cosine similarity. Hybrid arms prefer unambiguous exact lexical hits. Otherwise lexical score must reach 0.24 or cosine 0.30, with runner-up margin at least 0.07. Scores are not probabilities.

A shared screen accepts a single unsigned integer up to nine digits, suppressing listed qualifiers, negations and several unsupported numeric forms. It does not understand unrestricted text. Multi-number corrections are deliberately scored against the corrected value. Distinct peers or missing readings give unknown. When any slot is unresolved, each system ranks archive titles against unresolved slots and reads at most one body. A linked amendment supersedes the corresponding primary evidence. This is bounded adaptive retrieval in a simulated archive. All neural arms use the same deterministic numeric and policy components. No generative agent or live external search is involved.

## Results

Accuracy includes correct abstentions. Exact measures all three resolved values including unknowns, without requiring correct attribution of every line. Coverage is the decision rate. False acceptance means approval when gold was reject or abstain. Latency in milliseconds covers warm extraction including embeddings, lookup and decision on an AMD EPYC 9V74 CPU, one ONNX intra-op thread, randomized arm order. It excludes model loading, scoring, signing and audit. Hardware load varies.

|Main arm, 1,200 each|Accuracy|Exact|Coverage|Abstain|False accepts|Median / p95 ms|
|---|---:|---:|---:|---:|---:|---:|
|Lexical|67.67%|55.00%|46.25%|53.75%|0/590|0.31 / 0.50|
|L3|92.00%|80.58%|70.58%|29.42%|0/590|12.41 / 18.48|
|Lexical + L3|92.00%|80.58%|70.58%|29.42%|0/590|12.41 / 18.68|
|L6|91.75%|78.25%|70.50%|29.50%|1/590|23.60 / 35.70|
|Lexical + L6|91.75%|78.25%|70.50%|29.50%|1/590|23.78 / 36.40|

|Accuracy by shift, 240 each|Reference|Layout|Terms|Policy|Joint|
|---|---:|---:|---:|---:|---:|
|Lexical|98.75%|98.75%|17.92%|96.25%|26.67%|
|L3 with or without overrides|98.75%|98.75%|93.33%|96.25%|72.92%|
|L6 with or without overrides|98.75%|98.75%|85.42%|96.25%|79.58%|

The prespecified L6 hybrid versus lexical joint contrast was +52.92 percentage points, 127 wins and zero losses, exact two-sided paired sign p ≈ 1.18 × 10⁻³⁸ under independent discordant signs. Reused phrases severely limit this interpretation. Lexical abstained on all joint documents. The hybrid covered 52.92%, achieved 66.67% exact vectors and improved from 71.67% before recovery to 79.58% after. No arm flipped decisions across the 240 layout pairs. Neither exact overrides nor the larger encoder consistently improved the main results.

### Negative findings

In the vocabulary condition, L6 missed one of two conflicting waiting times (38 and 37) and approved. Both L6 arms failed on this same case. Replaying the numeric comparisons could not detect the missing link. Across the 100 inline-correction variants the L6 hybrid achieved 68% decision accuracy and **zero** exact vectors. Policies can mask extraction failures whenever the remaining evidence suffices. The test set is now public and should be treated as regression material.

### Exploratory replication

After observing the abstaining baseline, we froze a [separate design](https://github.com/thomgiroux/mendacium-site/tree/35ae0a7/proof/semantic) for 288 fresh seeds. Each field independently mixes conventional and unfamiliar terms. The six domains cover employment, transport, accounts, music, physical dimensions and housing. The dictionary includes all noun lemmas for each canonical field in WordNet 3.0. No decision threshold changed. Replication ran alongside main replay, so compare latency within a trial.

|Arm|Accuracy|Exact|Coverage|Abstain|False accepts|Median / p95 ms|
|---|---:|---:|---:|---:|---:|---:|
|Lexical|42.36%|7.64%|23.96%|76.04%|0/150|0.20 / 0.35|
|WordNet|53.12%|12.50%|34.72%|65.28%|0/150|0.70 / 1.31|
|L6|65.62%|25.69%|47.22%|52.78%|0/150|28.45 / 45.32|
|WordNet + L6|70.14%|29.86%|51.74%|48.26%|0/150|28.27 / 47.85|

The hybrid gained 17.01 percentage points over WordNet with recovery, and 62.50% versus 47.92% before lookup. Net additional correct decisions by domain were 11, 10, 2, 4, 15 and 7 out of 48 each. A post hoc two-sided sign-flip analysis over all 64 domain sign assignments gives p = 0.03125 under exchangeability. Six purpose-built domains offer limited external validity. Zero observed false approvals cannot establish a zero error rate. An expert-maintained ontology, contextual entailment and more complex retrieval remain untested comparators.

## Certificate model and limits

Each certificate includes the document and policy digest, every opened line, UTF-8 byte intervals, proposed field, score, numeric reading, prior and final vectors, archive index and decision. The Node checker compares to a caller-supplied document, repeats qualification and resolution independently, invokes Guard on each conditional atom and enumerates eight Boolean completions. Guard's verified flag here describes a simulated atom assumed for the calculation. Invariance independently expresses the threshold as a disjunction of sufficient coalitions and checks both gold and predicted vectors. The main audit additionally re-creates every link and archive choice using pinned models. Agreement between two encoders is correlated evidence.

The optional Node functions attest(doc, certificate, privateKey) and checkSigned(doc, envelope, trustedPublicKey) sign and verify the issuer's certificate with Ed25519 over domain-separated, sorted-key JSON. Trust the public key independently. Trial traces are unsigned. Neither the digest nor a receipt establishes original authorship, freshness, retrieval completeness, semantic truth or factual truth. A regression test swaps two fields, signs the internally consistent error and verifies that semantics remain explicitly unproven. Use only synthetic inputs. Assumptions include trusted structured policy, three distinct fields, one fact per line, consistent implicit units, trusted amendment precedence and English. This is unsuitable for authorizing real actions.

## Reproduce

Use Python 3.12 and Node 24 from the repository or extracted SDK root. Model revisions and file hashes are in models.py. The initial downloads use the public [L6](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) and [L3](https://huggingface.co/sentence-transformers/paraphrase-MiniLM-L3-v2) repositories and NLTK WordNet. Weights are not bundled. After setup all computation runs locally.

```sh
python3.12 -m venv .proof-env
. .proof-env/bin/activate
S=proof/semantic
W=$(mktemp -d)
export TOKENIZERS_PARALLELISM=false
python -m pip install -r "$S/requirements.txt" nltk==3.10.4
python "$S/models.py" "$W"
mkdir -p "$W/corpora"
curl -fLsS https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/corpora/wordnet.zip -o "$W/corpora/wordnet.zip"
python "$S/local.py" "$W" "$S/sample.json" > "$W/output.json"
python "$S/local.py" "$W" "$S/sample.json" "$W/output.json"
python "$S/experiment.py" dev "$W" "$W/dev"
python "$S/experiment.py" test "$W" "$W/main"
python "$S/audit.py" "$W/main" "$W"
python "$S/transfer.py" "$W" "$W/extra"
node "$S/replay.mjs" < "$W/extra/transfer.jsonl"
python "$S/paired.py" "$W/extra/transfer.jsonl"
node --test tests/semantic.test.mjs
python -m unittest discover -s tests -p test_semantic.py
```

Compare trace_digest in main/semantic.json and extra/transfer.json under W with proof/semantic.json and proof/transfer.json. Digests omit timing but include rounded similarities, which may differ across runtimes. Inspect individual outputs before interpreting mismatches. The standalone local example uses canonical labels without a domain glossary. MCP get_proof_metadata includes both studies under semantic. evaluate_proof_demo with scenario semantic and repair true runs the checker on recorded local inference. It never receives arbitrary document content.
