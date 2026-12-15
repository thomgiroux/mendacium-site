# Atlas laboratory 0.2 · When complete decisions hide incorrect evidence

December 2026 · Synthetic research for review

## Findings

A generated scoring program reached 285 exact vectors across 288 fresh documents, versus 268 with the underlying joint assignment alone. Both groups contain highly repetitive counterfactual pairs. Perfect decision accuracy on this sample masks three incomplete or incorrect vectors. The program failed earlier regressions and is rejected.

A separate exploratory follow-up corrected **both** previously published false approvals. In one case two incompatible outbound-trip counts required abstention. In the other, 84 was the deposit and 20 the remaining balance. The correct decision was rejection. On those 120 override cases, exact vectors rose from 58 to 113, coverage from 58 to 88 and false approvals fell from 2/60 to 0/60. An amendment lookup restored coverage in the older 288-case Proof regression (215 to 216), where exact vectors rose from 233 to 240. All are public diagnostics that informed engineering.

A fresh equivalence replication then blocked this approach. Exact vectors rose from 46 to 134 of 144 compared with Atlas v0.1 consistency, while unsupported asserted fields rose from 6 to 12. Both systems had zero false approvals among only 35 non-approvals. The approximate Wilson 95% upper bound even under independence is 9.9%. Repeated phrases and shared latent cases further limit inference. The selected program alone recovered 123 exact vectors on this replication. Eleven additional recoveries come from the combination of language-model votes and amendment handling. The study does not isolate those contributions on the fresh family.

## What ran autonomously

The trusted component extracts integer evidence using Proof and Atlas 0.1, groups normalized mentions and builds features for four possible fields, including a distractor. It uses exact and WordNet matches, MiniLM L6, MiniLM L3, BGE-small and noun definition similarities. Row margins compare a label to competitors for a phrase. Column margins compare that phrase to competitors for a label. Repeated mentions share the same assignment. Distinct phrases must map to distinct fields. This strong synthetic assumption breaks for many real documents. Conflicting peers stay unresolved unless a matching revision is available.

The search compares each wrong training assignment with the generator's intended field. A proposed hypothesis is a numerical expression predicted to raise the intended field's score above its rival. The worker ranks terminals and their arithmetic combinations by mean tanh-transformed score differences. The main search penalizes inversions on a sampled set of control comparisons. It generates standalone programs and descendants that add linear or squared subexpressions to the current parent. Each program is compiled to stack instructions, executed against feature matrices and scored with a maximum-weight joint assignment. No language model writes Python. The program language, features, fitness, family generators, and follow-up designs are engineered. The worker synthesizes expressions and selects parents from observed errors. This is bounded symbolic program synthesis, without general autonomous scientific reasoning.

The validation gate compares every proposed child against its parent. It rejects any loss in correct decisions, coverage, complete vectors, unresolved conflict detection or paired correctness, or any additional false approvals, unsupported assertions or missing fields. Improvements in training and validation fitness are both required. Fitness is four times the exact count plus correct decisions and correctly linked mentions, less eight times false approvals and twice incorrect field assertions. No held-out data are used for breeding. The baseline in the final comparisons is the rejected Atlas 0.1 consistency experiment, not production Proof.

### Evolution and negative results

- Pilot, commit 0234f28. The joint seed had just two training link errors. All 30 proposed expressions failed. Harder domains and control comparisons were added using development feedback.
- Main, 13fe0f7. Five generations proposed 30 programs. Three were retained on development, including a commutative duplicate. Two distinct improvements added BGE contrast and L6 definition and margin evidence. Validation exact rose from 158 to 165 of 192. Selection was frozen before running the published regressions and both new policy families at d529942. The odd-parity and conditional families each contain 72 paired worlds with independently enumerated answers. Both passed, while older threshold and exception regressions failed. The generated expression resolved the departure conflict but confused deposits with balance.
- Incident follow-up, 9a0154f. Local Qwen2.5 1.5B first voted for a label given a phrase. This increased override false approvals to three. Reversing the query to pick a phrase given a label resolved both incidents, but lost coverage elsewhere. The recovery version permits one matching amendment when no peer identifies a field. It passed the three published groups. This engineering sequence was exploratory. The subsequent equivalence rule accepts if C passes or A and B agree. Its 72 pairs use new domains, including missing evidence with an amendment. No further changes were selected on those scores.
- Continuation tested memory and duplicate suppression on development only. It generated 30 additional proposals and retained five. It reused the main validation set, so its results are descriptive only. No final tests were reopened for selection. The counts refer to proposals, not mathematically unique architectures.

The language-model follow-up uses a vocabulary collected across each unlabeled batch. This gives it access to phrases outside an individual document and limits applicability to streaming use. The model receives no document numbers or decisions. A vote adds one point. A wrong vote can outweigh correct semantic evidence. All 120 local responses are archived. The generated program received no test labels. All reported test families are now public and spent.

The counterexample finder enumerates every nonempty line subset of four-line training controls and recomputes competition using cached rounded features. It rebuilds the partial gold vector, scores every subset and records a smallest witness per affected parent. Seven of 168 controls had at least one false approval across 2,520 probes. For example, money retained and money received were mislinked after context was removed. Minimality is by remaining line count within each control. This does not establish minimal text edits or estimate population risk.

## Related work

[FunSearch](https://doi.org/10.1038/s41586-023-06924-6) combines proposed programs with external evaluators and populations. [Darwin Gödel Machine](https://arxiv.org/abs/2505.22954) archives self-modifying coding agents. Atlas instead evolves a restricted scorer and preserves rejected proposals alongside the source-level regression evidence. [The AI Scientist](https://arxiv.org/abs/2408.06292) and [Agent Laboratory](https://arxiv.org/abs/2501.04227) automate broader research workflows. [Co-Scientist](https://arxiv.org/abs/2502.18864) emphasizes generation, debate and ranking of scientific hypotheses. Here only executable numerical hypotheses and measured consequences enter selection. The distinctive engineering emphasis is traceable rejection when evidence quality deteriorates despite higher decision accuracy. No priority or performance comparison against these systems is claimed. They were compared by design, without running those frameworks.

## Isolation and limits

Each synthesis and execution request uses a new Linux subprocess with no inherited environment, a temporary working directory and only standard pipes. Before reading a request the trusted worker sets 8 CPU seconds, 192 MiB virtual memory, zero file growth and core dumps, a three-descriptor limit, and a default-deny seccomp syscall filter. The supervisor imposes a 12-second timeout. Missing Linux libseccomp support fails closed. Only a finite expression language runs (63 instructions, depth 12). No eval, host shell, arbitrary imports or native candidate binaries. Embedding extraction, model serving, joins, scoring and reporting are trusted operations outside that sandbox. This boundary is designed for these arithmetic programs only. It is not certified for arbitrary hostile binaries. No candidate is promoted or run on the website.

## Reproduction

Use Linux with libseccomp.so.2, Python 3.12 and the repository root. Replay needs no network or model packages.

```sh
python -m unittest discover -s tests -p test_atlas_lab.py
python -m atlas.lab.report
```

Replay regenerates the main and continuation proposals, executes all archived programs including the pilot against stored features, reconstructs the evaluation documents and checks every reported comparison against recorded predictions. It does not independently attest that cached embeddings came from a given model. Use a clean output directory with `python -m atlas.lab.report /tmp/atlas-review` to write a report, findings and minimized examples. The website receives only allowlisted static files. Raw feature matrices, worker and responses remain in the public repository.

For CPU inference use the Proof 0.2 environment and the pinned WordNet archive. Weights are downloaded only in setup.

```sh
W=$(mktemp -d)
python3.12 -m venv "$W/env"
. "$W/env/bin/activate"
python -m pip install -r proof/semantic/requirements.txt nltk==3.10.4
mkdir -p "$W/models/corpora"
curl -fsSL https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/corpora/wordnet.zip -o "$W/models/corpora/wordnet.zip"
python proof/semantic/models.py "$W/models"
python -c 'from atlas.lab.evidence import setup; from pathlib import Path; import sys; setup(Path(sys.argv[1]))' "$W/models"
python -m atlas.lab.cycle "$W/models" "$W/new"
python -m atlas.lab.confirm "$W/models" "$W/recorded"
```

Cycle runs a new five-generation development search, excluding historical pilot and main programs. Reusing its directory resumes from memory. Keep that directory for subsequent runs. It writes hypotheses, rejection reasons, witnesses and a local proposal. The separate confirm command deliberately replays only the frozen historical selection. Do not use the published cases to select a new candidate. File-level digests are in lab.json. BGE is pinned at 5c38ec7c405ec4b44b94cc5a9bb96e735b38267a. Differences in numeric libraries may change the search path.

To repeat the language-model ablations use llama.cpp b7012 with the public [Qwen weights](https://huggingface.co/bartowski/Qwen2.5-1.5B-Instruct-GGUF/resolve/9eadc66189c7641e1ddd226b8267a9119b2ce2d4/Qwen2.5-1.5B-Instruct-Q4_K_M.gguf), SHA-256 1adf0b11065d8ad2e8123ea110d1ec956dab4ab038eab665614adba04b6c3370. Start a loopback-only server in a separate terminal with the downloaded file.

```sh
llama-server -m Qwen2.5-1.5B-Instruct-Q4_K_M.gguf --host 127.0.0.1 --port 8787 -t 2 -c 1024 -np 1 --no-webui
```

Then run the following in the activated environment. Compare the outputs to archive/votes.jsonl, archive/inverse.jsonl and archive/replication.jsonl. Temperature is zero and the seed is 42. These settings do not guarantee identical results on every platform.

```sh
python -m atlas.lab.challenge "$W/direct.jsonl"
python -m atlas.lab.challenge "$W/inverse.jsonl" --reverse
python -m atlas.lab.replication "$W/models" "$W/replication"
```
