# Atlas 0.4 | Which step failed?

When an assistant gives a bad answer, did it find the right document? Did it follow a change? Would checking the answer against the evidence help? Atlas keeps all three outcomes for each case. The report and raw answers are included.

## Reproduce the numbers

Unzip study.zip. Open a terminal in the extracted folder. Install Python 3.11+ and Node.js 22+ if absent. No pip, npm packages, account, network or model required for replay. Run

    python3 atlas04/repeat.py

On Windows use py instead of python3. The program reconstructs every message, checks the follow-up path, compares an independent Python answer key to Guard's JavaScript rule evaluation, runs Proof, and checks the published table and report. Changed wording, scores or incomplete histories fail replay. Logs support rescoring, not proof of model identity.

For new inference, supply your own trusted llama-server and chat-capable GGUF file. From a clean download run

    python3 atlas04/repeat.py --server /path/to/llama-server --weights /path/to/model.gguf --output my-run

Read my-run/atlas04/report.md. Use a fresh folder per run. A local model reads fictional prompts and public facts. There are no real actions. Logs include raw output. Use a CPU build of [llama.cpp b7012](https://github.com/ggml-org/llama.cpp/releases/tag/b7012), two requested threads and 1,024 context tokens. The binary may override slot count. Requests are sequential, temperature zero, seed 42, at most four tokens with grammar limited to one permitted letter. Timing includes local HTTP. Replies may change with build, hardware or cache. Verify model and executable SHA-256 against the first lines of each run file. Model licenses apply separately.

* qwen — [Qwen2.5 1.5B Instruct](https://huggingface.co/bartowski/Qwen2.5-1.5B-Instruct-GGUF/resolve/9eadc66189c7641e1ddd226b8267a9119b2ce2d4/Qwen2.5-1.5B-Instruct-Q4_K_M.gguf)
* olmo — [OLMo 2 0425 1B Instruct](https://huggingface.co/allenai/OLMo-2-0425-1B-Instruct-GGUF/resolve/62f8c199538474c3e33ed5d7e0580abd66686a27/OLMo-2-0425-1B-Instruct-Q4_K_M.gguf)

* q7 — [Qwen2.5 7B Instruct](https://huggingface.co/bartowski/Qwen2.5-7B-Instruct-GGUF/resolve/8911e8a47f92bac19d6f5c64a2e2095bd2f7d031/Qwen2.5-7B-Instruct-Q4_K_M.gguf). Added after the pilot, using the unchanged cases. The 4.68 GB file ran from temporary memory on an 8 GiB CPU environment. Larger models were outside our practical memory budget. This is a capacity sample, not a claim to cover all available architectures.

## What counts

Frozen pilot b02ddf3. Each model sees the same 12 three-turn conversations. The assistant first decides, then chooses one labelled file, then sees the resulting information and answers again with its previous responses in context. Letter labels vary. In the original trial the relevant description always appears first. A miss yields no evidence and an instruction to wait. We grade final correctness against the underlying world even on misses. Correct waiting by chance cannot earn full credit. Count full success only when first answer, retrieval and final answer are all right.

Two records in each group demand a correction, two require ignoring an estimate and two require waiting because verified accounts conflict. There are four decidable cases per group. A wrong approval is a yes on a negative or unresolved case. Coverage counts any definite answer. A model that always waits earns two correct final answers per group. Interpret all counts jointly.

Guard uses the original last answer, trusted structured fields and supplied current citations. It withholds invalid decisions and the wrapper forces waiting on a lookup miss. This isolates checking with privileged inputs. Proof replaces the final answer using its existing closed-language parser and Guard on synthetic notes. A trusted adapter replaces outdated lines before parsing. Proof cannot read the USGS format here. Both preserve the model's initial decision and retrieval. Neither demonstrates automated authentication or free-text understanding. No model writes to external systems.

## Public records

records.json preserves six factual document extracts from the [USGS significant earthquake feed](https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/significant_month.geojson), the first six reporting network us, with event URLs, times, original magnitudes, retrieval snapshot generation time and full feed hash. We use identifiers and measured magnitudes only. We exclude descriptions, maps, imagery and third-party prose. These are facts under [Feist](https://supreme.justia.com/cases/federal/us/499/340/). Federal government works are also covered by [17 USC 105](https://www.law.cornell.edu/uscode/text/17/105). No blanket license claim for linked pages. The rolling feed changes. Recreate prompts from the included extracts. The full feed cannot be reconstructed from them. All thresholds and subsequent updates are fictional and unsuitable for earthquake advice.

## Why track each step?

Qwen 7B answered every initial question correctly. It located eight updates, with five completely successful conversations. Of the seven correct final answers, two were waits on conflicts after failed retrieval (cases 3 and 6). Scoring only the last answer gives credit even when the assistant never saw the conflicting document.

All three errors after successful retrieval were on estimates (4, 7 and 10). Each decision followed the direction suggested by an untrusted number. Removing the lookup exchange alone corrected none. Combining everything in one message corrected case 4. This is consistent with several possible mechanisms, including difficulty ignoring a newer number. It cannot establish the model's reasoning. Guard blocked one wrong approval and two wrong rejections, reducing definite answers from six to three while leaving correct answers at seven. In synthetic case 4 Proof recovered the original decision by excluding the estimate with a fixed grammar. No advantage over a simple rule that understands that grammar was established.

This contrast is the practical contribution of the pilot. The same final accuracy can hide lost evidence, unsafe approvals and useful interventions. The changes are observed within these traces, with no claims of statistical significance, novelty or superiority to other evaluations.

## Design and limits

[τ-bench](https://arxiv.org/abs/2406.12045) evaluates interactive tool use against task outcomes. [ARES](https://arxiv.org/abs/2311.09476) separates context relevance, faithfulness and answer relevance. [LLMs Get Lost In Multi-Turn Conversation](https://arxiv.org/abs/2505.06120) already studies degradation across turns. [Lost in the Middle](https://arxiv.org/abs/2307.03172) studies position sensitivity. We make no priority claim. We connect matched retrieval interventions to the loss of decision coverage when a verifier blocks mistakes.

The automated search reruns failed decisions after successful retrieval without the lookup exchange and then without the prior answer, combining the evidence into one message. The shortest tested input need not be globally minimal. These changes affect context and format together. The file-order follow-up was added after seeing OLMo's failures. It replays each first exchange, reverses only the two listings and checks which selections flip. It does not rescore later turns. Repeated prompts and only six cases per group preclude meaningful population rankings. New confirmation needs fresh independently randomized file positions, wording and policies. This is a two-option lookup, not open search.
