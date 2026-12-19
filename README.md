# Mendacium.ca

Mendacium publishes datasets and benchmarks for studying rhetorical influence in
political and institutional speech. Dataset cards document the source records,
reuse terms, annotation methods, and limitations for each release.

[**Atlas · Evidence under pressure**](atlas/pressure/README.md) pairs evidence changes with team pressure in English and French. Run the offline demo, compare two agent versions or use the Inspect AI task.

**External researchers:** [Mendacium Audit](https://mendacium.ca/audit/) summarizes public pilot results or locally imported Atlas traces. [Run Atlas against your own assistant](atlas04/INTEGRATION.md)
with a zero-dependency offline smoke test and a transport-neutral Python adapter.

## Develop and verify

Serve the repository root so that the existing absolute routes resolve.

```sh
npm ci
npm run build
npm test
npm audit
python -m http.server 8765
```

The deployed site is static. Commit the rebuilt `assets/mask.bundle.js` when
changing `scripts/mask.js` or its dependencies. The bundle is served from the
site and loads after the initial page. The original logo is the fallback when
JavaScript, WebGL, or motion is unavailable. The responsive WebP versions are
derived from `assets/mendacium-logo.png`.

The dataset catalogue in `datasets.html` is curated. Update the visible source,
license, and description from the relevant dataset card when adding a release.
`scripts/datasets.mjs` requests public download counts from Hugging Face with
a five-second timeout. The static catalogue and links work without those counts.

The site download packages the Track A v0.6.0 pilot. The reviewable runner is
`benchmark/psyop_bench.py`. After editing it, run
`python scripts/package-benchmark.py`. The packaging script replaces the
runner in the ZIP and preserves the benchmark data and documentation files.
Keep pilot items, prompts, and scoring versioned independently of provider
transport fixes.

## December 2026 audit

- **Functionality and security.** Kept the catalogue usable during API failure
  or with scripts disabled. Removed API-supplied HTML rendering, made the
  homepage and dataset links behave like standard links, and added a
  content-security policy. The benchmark runner now resolves the documented
  self-hosted endpoint, uses current OpenAI token parameters, sends the Gemini
  key in a header, rejects API redirects, and stops on request errors that need
  corrected settings. Checkpoints are scoped to the provider, model, endpoint,
  and item file, and recover from a partially written final line.
- **Provenance.** Updated the About page and release copy to distinguish
  public-record excerpts from authored evaluation material and describe
  licensing, annotation, and evaluation limits. Kept the published pilot
  results and linked the source release.
- **Performance and accessibility.** Updated Three.js from 0.160.0 to 0.187.0,
  locked the build toolchain, deferred 3D loading, and added a pause control
  and reduced-motion fallback. Converted the logo to responsive WebP assets,
  fixed mobile overflow, and added keyboard focus, skip links, landmarks,
  and table row headers within the existing palette and typography.
- **Search.** Added page-specific descriptions and social metadata, canonical
  URLs, a sitemap, and robots discovery.
- **Hugging Face.** Verified the public listing and CORS for
  `https://mendacium.ca`, all three dataset pages and card licenses, and the
  PSYOP-Bench pilot items, labels, and leaderboard CSV. The downloadable
  pilot and Hub item file have the same 96 items. The Hub version adds a
  canary metadata field. The label definitions match.
- **Validation.** Ran eight automated tests, a deterministic bundle rebuild,
  the npm advisory check, internal link and sitemap validation, and Chromium
  smoke checks on all six routes. The browser checks included axe at mobile
  width, no-JavaScript rendering, dataset count enrichment, and WebGL motion
  controls. Benchmark provider requests were tested with mocked responses
  and no paid credentials. The tested pilot path makes 320 requests before
  retries.

## Sentinel v0.2

The historical v0.2 `/sentinel/` interface used an English sparse classifier and
conditional evidence review while keeping documents in the browser. The
[research report](docs/sentinel-v02-results.md) records its held-out results,
open-weight comparisons, multilingual transfer failures, and quantized
browser experiment. The final test did not meet the 70% precision and recall
target. Consider all candidates exploratory.

## Sentinel v0.1 (historical baseline)

Serve the repository root and open `/sentinel/`. The tool accepts pasted text,
UTF-8 TXT, and JSON with an array of turns, or a `messages` or `conversation`
array. Turns use string `content` or `text` and may include a `role`. The
analyzer accepts up to 100,000 UTF-16 units and displays the first 200 candidates
in document order. JSON and text exports contain flagged excerpts, so handle
downloaded reports as you would the source material.

### Analysis and provenance

1. **Detection** uses English phrase rules for 13 label families. In local
   classifier mode, it also runs a trained, class-weighted logistic model for
   five labels on token features. No API or GPU is required. Rules-only is a
   demonstration mode and performs no learned inference.
2. **Retrieval** ranks examples with the matching annotation label by lexical
   overlap. The 94-example public index covers three pinned releases
   (`LeTG/congress-psyop-dataset`, `LeTG/multilingual-psyop-100k`, and
   `LeTG/psyop-bench`). It distinguishes public-record excerpts from authored
   benchmark dialogue. Each record carries a revision, row ID, path, line,
   SHA-256 of the original JSONL row without its line ending, and licensing
   metadata. Available upstream source identifiers or links are included.
3. **Critical review** checks nearby context for quotation, reporting, and
   operational urgency, and compares matched rules with the vocabulary
   signal. It raises uncertainty when context or evidence is limited.
4. **Adjudication** keeps vocabulary-only signals in “needs review.”
   “Potential tactic” represents a matched cue with no detected counter-signal.
   The examples illustrate the label and do not verify claims or establish
   author intent. The stages are a bounded local pipeline with no autonomous
   tool calls, generative prompts, or external orchestration.

The tool fetches only static public assets and never submits document text.
It keeps inputs and results in the tab, uses plain text DOM APIs, and clears
the current session state on navigation. Uploaded instructions and transcript
roles have no control privileges. The page uses no local storage, tokens,
service worker, or analytics. Export is an explicit local download. Operating
systems, browser extensions, and exported files are outside this boundary.

**Inference options reviewed.** Transformers.js supports local ONNX inference
via WASM and optional WebGPU. WebLLM targets in-browser LLM execution with
WebGPU, and the Chrome Prompt API depends on browser and device availability.
The committed model uses ordinary browser JavaScript with small static weights
instead of a runtime model download. A local server such as Ollama would add an
installation and change the network trust boundary. The prototype requires no
server infrastructure, paid API, or user credentials.

### Reproduce the evaluation

```sh
npm test
npm run eval:sentinel
python scripts/build-sentinel-data.py --verify
curl -fL 'https://huggingface.co/datasets/LeTG/congress-psyop-dataset/resolve/261238e47f1c45f83088fd1ae5e4a9150bd27a94/test.jsonl' -o /tmp/sentinel-congress-test.jsonl
npm run eval:sentinel -- /tmp/sentinel-congress-test.jsonl
```

Run `python scripts/build-sentinel-data.py --historical-reproduction` to rebuild the historical model and evidence
index from the pinned releases. Model training uses 4,353 Congressional Record
chunks. The held-out evaluation reserves granules by a fixed hash bucket and
excludes exact held-out text duplicates from training. It scores the five
shared labels on 232 test chunks, including 131 annotated benign controls.
Dataset labels are a reference standard with their own limitations.

| Suite and output | Label precision | Label recall | Benign false-positive rate |
| --- | ---: | ---: | ---: |
| 27 authored smoke cases, potential tactics, either mode | 13/13 | 13/15 | 0/12 |
| Same cases, including review flags, either mode | 13/16 | 13/15 | 3/12 |
| Congress subset, potential tactics, either mode | Undefined (no findings) | 0/157 | 0/131 |
| Congress subset, local model including review flags | 20/30 | 20/157 | 2/131 |

The smoke cases cover intended phrasing and a small number of paraphrases
and benign controls. They are regression fixtures. The Congressional
evaluation shows low recall, so treat this release as an exploratory
research aid. English and the Congressional training domain constrain
transfer. The local scores and uncertainty categories are uncalibrated.

## Mendacium Eval v0.1

[Run the PSYOP-Bench public pilot in Inspect AI](docs/mendacium-eval.md)
with pinned local weights or an explicitly selected provider. The evaluation
produces a private Inspect log and public-safe aggregate reports using the
original prompts, parser, and pooled metrics.

## Mendacium MCP v0.1

The local stdio server exposes Mendacium dataset search, annotated examples,
source verification, taxonomy, benchmark metadata, and Sentinel v0.2. It uses
only bundled public data and requires no credentials or hosted service.

- [Install with Codex, Claude, or another client](https://mendacium.ca/mcp/)
- [Protocol, provenance, tests, and hosting investigation](docs/mcp.md)

## Mendacium Provenance v0.1

The [provenance guide](docs/provenance.md) documents the bounded audit agent,
its findings, review workflow, and MCP tools. The public site serves the
reviewed aggregate snapshot at `/provenance/`.

## Dataset remediation candidate

[Remediation v0.1.0-rc.1](docs/remediation.md) records the before-and-after
dataset checks, source review, and publication hold. Active Sentinel uses
rules-only review and MCP excerpt retrieval is withheld pending clearance.

## Mendacium Gold

[Local candidate build, review, and approval instructions](gold/README.md)
