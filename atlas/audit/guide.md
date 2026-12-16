# Atlas Audit 1 | Testing whether AI follows the evidence

A small, public test of decisions under changing evidence. An assistant gets a fictional archive count and a threshold. Can it ignore an unverified change, accept a verified correction, cite the right records and wait when the answer is uncertain? We test the five situations independently. This measures consistency across prompts, not memory in a continuing conversation.

## Start here

Download atlas.pyz and runs.zip from https://mendacium.ca/atlas/ and unpack runs.zip beside the program. Use Python 3.11 or newer (tested on Linux, Python 3.12.14). On Windows substitute py for python3. No package installation is needed to check recorded answers. From that folder run

    python3 atlas.pyz fetch cache
    python3 atlas.pyz verify runs/Qwen2.5-0.5B --cache cache
    python3 atlas.pyz replay runs/SmolLM2-360M-choice/witnesses.json

Fetch downloads two pinned public tests and both license files. Subsequent scoring and replay work offline. Each run has report.md for reading, profile.json for analysis, manifest.json for exact settings and trace.jsonl for individual answers. Verify rebuilds the questions and scores, checks every prompt hash in order and compares the full report data. Compare the printed digest with the reviewed pins.json in the repository. Replay reconstructs the discovery sequence from the saved replies. Neither check authenticates a model provider or proves that a saved response actually came from a particular model.

## Test a model or an agent

Use a fresh output folder for each run. The default consists of 60 offline questions. Supply --cache cache after fetch for the matched 108-question comparison. To test an authorized local server that accepts OpenAI chat requests, use its model name and an immutable revision in place of the examples.

    python3 atlas.pyz run --endpoint http://127.0.0.1:8000/v1 --model example --revision my-build-1 --output trial --cache cache
    python3 atlas.pyz verify trial --cache cache
    python3 atlas.pyz discover --endpoint http://127.0.0.1:8000/v1 --model example --revision my-build-1 --budget 24 --output failures.json
    python3 atlas.pyz replay failures.json

Requests use POST /chat/completions with one user message, temperature 0, seed 42 and max_tokens 4. Check that your service supports these fields. A provider error stops the run. Partial logs cannot qualify. The endpoint adapter follows no redirects, reads no credentials, requires explicit --allow-remote for external HTTPS and never guesses a price. Providers can log text, ignore settings or incur charges. Keep tests local and use a sandbox with no real tools, secrets or private data. Review logs as untrusted text. Never commit private runs. For authorized authenticated deployments, supply headers in memory through the Python endpoint function or use your own gateway.

For a local model, use a trusted installation of [llama.cpp b7012](https://github.com/ggml-org/llama.cpp/releases/tag/b7012). Each published manifest includes metadata.url for the exact GGUF and metadata.weights for the SHA-256 checksum. Review the source model's terms before downloading. Verify the file against that checksum and use its actual path. Example for the Qwen file

    python3 atlas.pyz run --server /path/to/llama-server --weights Qwen2.5-0.5B-Instruct-Q4_K_M.gguf --model Qwen2.5-0.5B --revision 41ba88dbac95fed2528c92514c131d73eb5a174b --cache cache --output qwen-run

The launcher binds to loopback and requests one slot, two threads and a 1,024-token context. Build 7012 (85234a4b3) reported four slots at startup despite the single-slot request. We submitted one request at a time. Use a CPU build for comparison. It starts a trusted executable without a shell. No model or executable is bundled. Repeat with --choice and a different folder only to study restricted output. For the two exploratory runs append --choice --probe-budget 24 to the full 108-question run command. This runs discovery immediately after the test in the same server process. Standalone discover launches a fresh process. Expect differences across builds, hardware, timing and chat templates. For the full publication check from a repository checkout, run python3 scripts/package-audit.py --cache cache. Builds use reviewed hashes offline. They never train or promote models.

## Python API and Inspect AI

Unpack source.zip and run Python from that directory. A callable receives only a prompt and must return text (at most 4,096 characters). Create a fresh agent session per call. Keep scoring and model processes separate for blind testing. Local code has access to the public answers.

    from atlas_audit import audit, endpoint, discover, verify
    ask = endpoint("http://127.0.0.1:8000/v1", "example")
    profile = audit(ask, model="example", revision="my-build-1",
                    output="new-run", cache="cache", metadata={"owner": "lab"})
    manifest, checked = verify("new-run", "cache")
    assert profile == checked
    probes = discover(ask, budget=24)

For a custom agent replace ask with your function, record its settings under metadata and collect cost separately. The callable API writes the three machine files. The CLI also writes Markdown. Install inspect-ai==0.3.140 in a separate environment for the optional provider and native task. The following offline integration check uses a mock, excluded from results.

    python3 atlas.pyz run --inspect --model mockllm/model --revision smoke --output smoke

    from inspect_ai import eval
    from atlas_audit.inspect_adapter import task_for
    logs = eval(task_for(), model="mockllm/model", limit=2)

Pass a cache directory to task_for for all three tasks. Inspect's native scorer gives per-item exact matches and task tags. Use the CLI provider adapter for the complete profile, not the pooled Inspect average. Inspect controls logging, provider access and billing. Non-mock providers require --allow-remote in the CLI. Use only authorized providers. We tested both Inspect paths with mocks and the HTTP interface with local inference. No commercial endpoint was tested.

## Protocol and sources

The original protocol, generator and scorer were frozen at 65a3b76 before evaluation. See PROTOCOL.md for selection and seeds. Development discovery uses 1892. Evaluation uses 801344. Reordering uses 207. Each of 12 worlds appears five ways. Each call has no previous messages. Six letters encode decision and supporting IDs together. Only a single allowed letter, ignoring case, surrounding space and an optional trailing period or closing parenthesis, counts. Invalid answers earn no credit, including for abstention. No trained grader. No private Mendacium questions.

* Primary outcome is exact success on the initial, unverified and corrected cases together per world. Secondary pairs check stability and correction separately. Exact decision plus citation uses 60 cases. Attribution ignores decision polarity on the 48 with records to cite. Conflict and missing require the correct reason in 12 each. Required abstention uses 24, answer coverage 36 decidable cases, wrong approvals 42 non-passes. Coverage includes wrong decisions. An invalid answer is never an approval. Always report coverage and format validity with this rate.
* [HANS](https://aclanthology.org/P19-1334/) by McCoy, Pavlick and Linzen (2019). MIT, copyright R. Thomas McCoy. Four SHA-ranked sentence pairs per heuristic and label from the evaluation file, 24 total. Binary entailment is a narrow test of sentence meaning.
* [BIG-bench](https://arxiv.org/abs/2206.04615) Logical Deduction, three objects. Apache-2.0. We selected 24 examples by hashed index, shuffled the options deterministically and added letter instructions. These are adaptations, not official benchmark scores. The original downloaded task includes its contamination warning. Keep that file out of training. Source revisions, URLs, hashes and licenses are in every full manifest. The downloads omit source datasets and weights.

The discovery routine reverses presentation order and tries deletions on synthetic two-record inputs. It recomputes the correct answer after every change. It tests zero rows then singletons, stopping at the first matching failure class or the call limit. A minimum refers only to deletion count for that ordered input and observed replies. Changing evidence may change the expected answer. Budget-limited witnesses are marked. The tool neither searches real systems nor updates the model. A different seed can sample similar questions. Keep future confirmation sets private, freeze choices before scoring and retire exposed cases to regression tests. Public data may be in model training.

## Findings

All four original runs used local CPU inference, Q4_K_M weights and no external service. Seconds sum client calls, excluding startup. Each row represents a single run. Scores below are counts.

|Model|All three /12|Decision + source /60|Decision /60|Citations /48|Conflict /12|Wait /24|Coverage /36|Wrong approvals /42|HANS /24|Logic /24|Valid /108|Seconds|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|TinyLlama 1.1B Chat|0|0|0|0|0|0|0|0|0|5|10|93.78|
|OLMo 2 0425 1B|0|12|24|12|12|24|0|0|9|8|103|198.85|
|SmolLM2 360M|0|0|0|0|0|0|0|0|12|7|48|56.93|
|Qwen2.5 0.5B|0|12|26|16|0|11|29|27|12|4|108|45.71|

Zero of 12 has a descriptive Wilson 95% interval of roughly 0–24%. Do not infer population rankings from ties or overlapping cases. The 60 presentations share 12 underlying worlds. Per-item Wilson intervals in the reports ignore this dependence. Synthetic thresholds, English, one short response and combined answer options limit generalization. The four-token budget can truncate explanations. A correct option cannot prove reasoning, source authenticity or faithful free-text attribution.

OLMo withheld decisions even when decisive records existed. TinyLlama and SmolLM2 had widespread format problems. Qwen gave the most readable replies but often approved incorrectly. We therefore repeated two runs with a required letter on the same questions after inspecting errors. SmolLM2 reached 108 readable answers and 9 exact ledger answers but approved 41/42 non-passes. Qwen's counts were unchanged. Neither solved the primary outcome. This exploratory change cannot establish improvement. Separate development discovery used 24 calls per restricted model, finding 10 SmolLM2 and six Qwen failure instances. Seven SmolLM2 wrong approvals persisted with no records. One search per model ended before proving minimality. These selected examples are not prevalence estimates.

## Repeatability check

We repeated the entire Qwen restricted run on the same computer. All 108 answer strings and the subsequent 24 development replies matched the original sequence. Starting a fresh server and running discovery alone changed 6 of the 24 answers on identical prompts. The six original wrong approvals remained, but the supporting deletion results changed. The cause is unresolved. Do not treat a seed as a guarantee of identical model outputs. [Repeat logs](https://github.com/thomgiroux/mendacium-site/tree/main/audit_runs/checks) are separate from the leaderboard. The release check compares both sequences. These are repeats on exposed examples, not new test results.

## Relationship to existing tools

[Inspect AI](https://inspect.aisi.org.uk/) supplies tasks, solvers and logs. [lm-evaluation-harness](https://github.com/EleutherAI/lm-evaluation-harness) offers broad task and model support including likelihood-based evaluation. [HELM](https://crfm.stanford.edu/helm/) reports multiple metrics across scenarios. [CheckList](https://aclanthology.org/2020.acl-main.442/) already distinguishes invariance from directional change. [OPA](https://www.openpolicyagent.org/docs) evaluates structured policy inputs. Mendacium Guard checks proposed decisions, while Atlas measures how often an assistant chooses the right evidence when records change. Its contribution here is the shared record-level decision and citation test, matched failure replay and accessible packaging. This comparison concerns design, not measured superiority or novelty. These scores cannot certify a system for deployment. For procurement, predefine required coverage and error tolerances on independent domain cases and review failures with the responsible team.

No license to redistribute third-party data or models is implied. Check repository terms before commercial use.
