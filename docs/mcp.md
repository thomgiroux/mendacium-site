# Mendacium MCP v0.1

**Active remediation gate.** Excerpt tools return a withheld status while original-source rights are unresolved. Sentinel runs rules-only. The excerpt and evaluation details below are historical unless indicated. See [remediation](remediation.md).

Mendacium MCP exposes a local, read-only Model Context Protocol server over
stdio. The [installation page](https://mendacium.ca/mcp/) includes Codex,
Claude Code, Claude Desktop, and generic stdio client setup. Use Node.js 22+
and install the locked runtime dependencies with `npm ci --omit=dev --ignore-scripts`.
Configure clients to launch `node /absolute/path/mendacium-site/mcp/server.mjs`.
Use the absolute Node executable path if a graphical client has a different PATH.

The server uses the official MCP SDK. Responses have numeric-safe bounded
parameters and a versioned `structuredContent` envelope with `schemaVersion`,
`tool`, and `data`. The text fallback contains equivalent JSON for clients
without native structured-output support.

| Tool | Main inputs | Scope |
| --- | --- | --- |
| `search_datasets` | Optional `query`, `limit` | Three curated catalog entries with pinned dataset-card citations |
| `search_annotated_examples` | Optional `query`, `tactic`, `dataset`, `limit` | Empty active index pending source clearance |
| `retrieve_source` | `citationId` | Withheld until the citation is cleared |
| `verify_provenance` | `citationId`, optional `expectedRowSha256` | Unavailable for historical citations during the rights hold |
| `get_tactic_taxonomy` | None | The 13 Track A draft taxonomy definitions, version and source digest |
| `get_proof_metadata` | None | Public synthetic extraction and verification results |
| `evaluate_proof_demo` | Scenario and repair flag | Unsigned synthetic evidence trace |
| `get_guard_metadata` | None | Public synthetic Guard comparison with aggregate metrics |
| `evaluate_guard_demo` | Scenario, decision, evidence | Pure policy check on a fixed synthetic ledger |
| `get_invariance_metadata` | None | Synthetic Invariance protocol and verified aggregate results |
| `get_benchmark_metadata` | None | Public release scope, aggregate metrics and an aggregate leaderboard citation |
| `get_provenance_audit` | Optional `dataset` | Reviewed release audit and intake quarantine counts |
| `list_expansion_proposals` | Optional `limit` | Candidate records awaiting human approval |
| `analyze_text` | `text`, optional `format`, `language`, `maxFindings` | Rules-only review, without historical examples |

Call `get_provenance_audit` for current findings, before-and-after counts
and the publication decision. Historical citation handles return
`found: false` under the active release gate.

## Provenance and benchmark boundaries

The build process retrieves allowlisted files from immutable Hugging Face
revisions, compares indexed excerpts and annotations with the original rows,
and archives the exact original line bytes as UTF-8 strings. It checks source
licenses against public domain, CC0 1.0, and CC BY 4.0, and compares source IDs
and normalized exact or contained text against public PSYOP-Bench development
passages to exclude known overlap. The published bundle contains 61 distinct
source rows for 62 annotation records. The taxonomy snapshot retains the
upstream draft status. Cross-dataset label definitions can differ.

The historical implementation checked the snapshot SHA-256, reconstructs dataset citations from
its own allowlist, validates each indexed annotation against the raw row,
and verifies the row SHA-256 without the original line terminator. Dataset
and source licenses are separate fields. Congressional citations point to
an official granule where available. A multilingual DOI may reference a
corpus rather than an individual document. Offline verification establishes
snapshot consistency with the pinned row that was fetched at build time.
It does not prove that an annotation, an upstream licensing claim, or a
speaker's assertion is correct. Citation handles identify local entries
and may be rejected by a different library version.

The runtime never loads benchmark items, answers, examples, scorers, or private
splits. Search, retrieval, and both primary and competing Sentinel references
use the same public-record allowlist. Taxonomy and aggregate results remain
accessible. The public pilot is independently accessible upstream. The MCP
filter cannot establish absence of overlap with unseen private benchmark
sources or guarantee that a client has not seen public pilot items elsewhere.

## Security and performance

The server has no caller-controlled file paths or URL fetches, no write tools,
and no network listener. Limits include 128 KiB stdio buffering, 250-character
search queries, 12,000 UTF-16 units of analysis input, and at most 20 returned
matches or findings. Extra tool parameters are rejected. Untrusted text is
passed to the deterministic Sentinel pipeline as data. The server does not
invoke an LLM, execute embedded instructions, store user text, or log tool
results. MCP clients and upstream chat providers have their own retention
and model-execution settings; tools can return flagged input excerpts to
the requesting client.

The pinned Sentinel v0.2 candidate detector achieved 64.9% precision,
27.0% recall, and 38.2% F1 on 209 source-separated English Congressional
Record chunks. It flagged one of 98 benign controls. These are the published
Sentinel measurements, not a fresh end-to-end estimate for the MCP wrapper,
which filters references and caps output. The aim of 70% precision and
recall was missed. Candidate scores are uncalibrated and findings need
human review. [Published evaluation](sentinel-v02-results.md)

## Free remote hosting investigation

- The static site can serve the installation page and bundled public data.
  A remote MCP service would require a separate Streamable HTTP handler.
- Cloudflare Workers Free is a plausible starting point for metadata tools.
  The published free Workers CPU limit is 10 ms per HTTP request. A local
  stress probe of 11,780 characters of repeated tactic cues took 34.5 ms
  median and 79.2 ms p95 in the analysis function on this test machine.
  These measurements are not Worker timings, but they do not demonstrate
  headroom for the free tier. The SDK offers a Web Standard HTTP transport.
  A Worker adapter would need a bundled data loader in place of Node
  filesystem reads, then budget and interoperability tests. [Workers limits](https://developers.cloudflare.com/workers/platform/limits/) · [Remote MCP guide](https://developers.cloudflare.com/agents/model-context-protocol/guides/remote-mcp-server/)
- A self-hosted Streamable HTTP process could use existing compute, with an
  ingress layer for authentication, origin checks, request quotas, TLS and
  payload-free logging. It would change the boundary for submitted text.
  No remote service, account, or billable resource was created. Local stdio
  remains the supported transport.

## Verify and reproduce

```sh
npm ci --ignore-scripts
npm test
npm run mcp:demo
python scripts/build-mcp-snapshot.py --verify
npm audit
```

The integration suite launches the executable in a child process using the
official MCP SDK client. It negotiates the protocol, lists all fourteen tools,
invokes them, checks license and digest agreement, and exercises rejected paths,
benchmark requests, size limits, unsupported language and injected instructions.
The demo uses the same real client transport. It checks the withheld source index
and returns a rules-only candidate for synthetic input. Codex CLI and Claude installation syntax is documented; no
signed-in client or model call is required to run the integration suite.

For an intentional snapshot update, run `python scripts/build-mcp-snapshot.py`,
inspect the provenance and dataset diffs, and review the new digest in
`mcp/research.mjs` before committing. Runtime hash pins are explicit so a
changed snapshot cannot be silently substituted.

The audit tools serve the checked-in aggregate [Provenance snapshot](provenance.md).
They perform no source discovery or intake approval during an MCP request.
