"""Render a human-readable report from the versioned remediation manifest."""
import argparse
import json
from pathlib import Path


def render(release):
    lines = [
        "# Mendacium remediation report", "",
        f"Candidate {release['release_candidate_version']}. Run {release['created_at']} UTC.", "",
        f"Official GovInfo granules sampled: {release.get('govinfo_granules_sampled', 0)}.", "",
        "| Dataset | Original rows | Structural review candidates | Cleared for release |",
        "| --- | ---: | ---: | ---: |",
    ]
    for name, dataset in release["datasets"].items():
        lines.append(f"| {name} | {dataset['before']['rows']:,} | "
                     f"{dataset['after_structural_screen']['rows']:,} | {dataset['redistribution_approved']:,} |")
    for name, dataset in release["datasets"].items():
        lines.extend(["", "## " + name, "", "| Quality metric | Before | After structural screen |",
                      "| --- | ---: | ---: |"])
        for field in ("normalized_duplicate_occurrences", "cross_split_normalized_groups", "cross_split_source_groups"):
            lines.append(f"| {field.replace('_', ' ')} | {dataset['before'][field]:,} | "
                         f"{dataset['after_structural_screen'][field]:,} |")
        lines.extend(["", "Flags may overlap.", ""])
        lines.extend(f"- {name.replace('_', ' ')}: {count:,}" for name, count in sorted(dataset["flag_counts"].items()))
        lines.extend(["", "Original-source trace outcomes:", ""])
        lines.extend(f"- {status.replace('_', ' ')}: {count:,}" for status, count in sorted(dataset["trace_status"].items()))
        lines.extend(["", "Rights review remains required for all structurally retained records.", ""])
    lines.extend(["", "## Multilingual format and annotation reconciliation", ""])
    lines.extend(f"- {name.replace('_', ' ')}: {count:,}" for name, count in sorted(release["reconciliation"].items()))
    lines.extend(["", "## Release gate", "", "Learned training and excerpt retrieval remain paused.",
                  "Overlap flags assess public benchmark text and do not establish prior training exposure.",
                  "Publication requires human approval. This pipeline makes no changes to Hugging Face."])
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    print(render(json.loads(args.manifest.read_text())), end="")
