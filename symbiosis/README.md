# Symbiosis

Run `python3 symbiosis/stage.py` from the repository root. Python 3.11+ rebuilds both pilots from synthetic cases and saved model outputs, runs eight tests and writes the site to `.cloudflare-dist/symbiosis/`. This build makes no network requests and runs no models.

Serve the staged directory over HTTP. The entry point is `/symbiosis/`. Each version contains an interactive report and a downloadable kit with the generated dataset, raw replies, annotations, analysis and reproduction instructions. See the two STUDY.md files for limitations. New inference is optional and downloads external model weights.

The two studies have different prompts, scoring rules and models. Avoid comparing percentages across versions. Review labels are AI judgments and have no independent human validation.
