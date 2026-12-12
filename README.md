# Mendacium.ca

Mendacium publishes datasets and benchmarks for studying rhetorical influence in
political and institutional speech. Dataset cards document the source records,
reuse terms, annotation methods, and limitations for each release.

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
