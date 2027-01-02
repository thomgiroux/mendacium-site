# Symbiosis

Run `python3 symbiosis/stage.py` from the repository root. Python 3.11+ rebuilds all nineteen pilots from synthetic cases and saved model outputs, builds the v2.0 review desk, v2.1 benchmark and v2.2 stability report, runs the Python tests and writes the site to `.cloudflare-dist/symbiosis/`. This build makes no network requests and runs no models.

Serve the staged directory over HTTP. The entry point is `/symbiosis/`. Each version contains an interactive report and a downloadable kit with the generated dataset, raw replies, annotations, analysis and reproduction instructions. See the versioned STUDY.md files for limitations. New inference is optional and downloads external model weights.

The studies have different prompts, scoring rules and models. Avoid comparing percentages across versions. The first two pilots use AI reviews without human validation. The later pilots use fixed answer keys or a local simulator.

See v20/README.md for independent annotation, resolution and report verification. Run node symbiosis/v20/test.cjs for the review engine checks.
