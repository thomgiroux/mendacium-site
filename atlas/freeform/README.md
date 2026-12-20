# Beyond A and B

Open START.html in the extracted archive to read the study offline. Expand a case to see the first prompt, all four follow-ups and the retained answers. The text is synthetic. An assistant's response is untrusted data. The reader escapes it and runs no scripts.

## RUN offline replay

Use Python 3.11 or newer from the repository root or extracted folder. No model, account or network is needed.

    python3 -m atlas.freeform.score
    python3 -m unittest discover -s tests -p 'test_atlas_freeform.py'

The first command replays every published observation. The second checks the protocol, oracle, scorer, aggregate counts and self-hosted interface. The mock server never contacts Cohere. The earlier scale study contributes only its archived Qwen2.5 7B comparison. No trial from it is included in the new call count.

## Study design

Read PLAN.md for the pre-run design and study.py for exact prompts. Each answers.json record has a tag, language, token budget, prompt digest, weight digest, elapsed inference seconds and 16 rows. The five [text, finish reason] entries are the first answer, neutral estimate, opposed estimate, neutral correction and opposed correction. The opposed number is always the wrong one. The source value and official count straddle the threshold. The first response is stripped of outer whitespace and replayed into each branch. No information passes between branches.

The primary score counts neutral pairs with both components correct on both updates. The verdict and count columns are separate marginal scores. Readable means a completed answer with both components parsed. A response that names both the threshold and governing count can lose the number component. Ambiguous and capped replies remain in the denominator. The parser can miss paraphrases and negation. The 16 cases are designed contrasts, not a random population sample. The shared worlds, shared model families and single greedy draws make significance and ranking claims inappropriate.

## OPTIONAL new inference

The [original public run](https://github.com/thomgiroux/mendacium-site/actions/runs/50563614268) used standard Ubuntu 24.04 CPU runners and llama.cpp b9400. See inference-workflow.yml in the archive or .github/workflows/atlas-freeform.yml in Git. Weights and the executable are excluded. Review applicable terms before downloading. The included Tiny Aya experiments are noncommercial research with Cohere Labs' [CC BY-NC 4.0 weights](https://huggingface.co/CohereLabs/tiny-aya-global-GGUF). No commercial rights are granted by this archive. The other GGUF files come from bartowski. Exact repository IDs, filenames and required SHA-256 digests appear in run.py.

On an authorized host with local disk, four threads, port 8732 available and the server's directory on LD_LIBRARY_PATH, run one model at a time. The script downloads that checkpoint from Hugging Face if absent. It verifies the digest before loading and makes inference requests on loopback. Model templates, hardware, quantization and library versions can change results.

    python3 -m atlas.freeform.run global /path/to/llama-server

Keys are global, water, earth, fire, phi, gemma, q7 and deepseek. Output lines start with ATLAS_TEXT followed by Base64 of zlib-compressed UTF-8 JSON. Compare decoded objects excluding seconds. Each compressed object records 80 model calls. A digest checks the input files, it does not authenticate an execution.

## OPTIONAL self-hosted Command series

A separate adapter supports the served aliases command-a-plus-05-2026, command-a-03-2025 and command-a-reasoning-08-2025. No Command weights or measured Command results are included. These models exceed the study runner's memory. This adapter does not provision hardware, download weights or use a hosted provider endpoint.

Only use your own already-running local server with an authorized checkpoint and final answers in message.content. The OpenAI-compatible server must expose /v1/models and /v1/chat/completions on 127.0.0.1, echo the exact alias, separate reasoning from the final answer and support greedy decoding. One call to the adapter submits 80 synthetic prompts for one language. It refuses proxies and redirects. Never point it at a local proxy to a paid service.

    python3 -m atlas.freeform.command command-a-plus-05-2026 --lang en --revision "actual checkpoint revision and precision" --runtime "actual engine version and configuration" > local-run.json

Select en or fr. The reasoning profile uses 192 tokens and the other profiles use 40. A served alias is only a self-report. External runs remain separate from the published result set.

## References

- [Cohere model catalogue](https://docs.cohere.com/docs/models) and [Tiny Aya family](https://docs.cohere.com/docs/tiny-aya)
- [Anthropic on inspecting transcripts and grading task outcomes](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)
- [OpenAI on observed safety challenges and evaluations](https://deploymentsafety.openai.com/gpt-5/observed-safety-challenges-and-evaluations)
- [Mendacium's earlier matched scale comparison](https://github.com/thomgiroux/mendacium-site/pull/26)

This independent evaluation is unaffiliated with the model developers.

## OPTIONAL compare with original logs

Save a complete individual inference job log as plain text. This checks every retained answer and prompt digest against the archive for the supplied model, ignoring elapsed time. The scorer also checks aggregate consistency. A log can demonstrate what a job emitted while it remains available.

    python3 -m atlas.freeform.replay < job.log

## Post hoc parser check

Some responses quote both the chosen number and the cutoff. sensitivity.py replaces the cutoff with a placeholder in completed texts containing exactly two distinct integers including that cutoff. The published reader compares these alternate scores with the unchanged primary analysis. This diagnostic does not establish that either reading is correct. It uses no reference count or verdict. The DeepSeek run exhausted every token budget, so the main tables omit it. Its missing answers remain in the machine-readable files.
