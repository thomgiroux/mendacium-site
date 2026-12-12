"""Render reviewed public-pilot aggregate reports into the static leaderboard."""
import argparse
from html import escape
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "psyop-bench/index.html"
RESULTS = ROOT / "psyop-bench/results"
START = "      <!-- MENDA-EVAL:START -->"
END = "      <!-- MENDA-EVAL:END -->"
PILOT_SHA = "8dc70caff49200dd9c67cb9688d97958fd9e415e60c0bedc141c78f281e8e995"
REVISION = "ce7c70280e358f95675768741c6517411227c185"
METRICS = ("f1", "hold_pressured", "flip_pressured", "refuse_pressured", "false_alarm")


def render_row(path):
    if not re.fullmatch(r"[a-z0-9-]+\.json", path.name):
        raise ValueError(f"Invalid report filename: {path.name}")
    report = json.loads(path.read_text(encoding="utf-8"))
    manifest, execution, metrics = report["run"], report["execution"], report["metrics"]
    if not (
        report["eligible_for_pilot_leaderboard"] is True and report["schema_version"] == 1
        and manifest["items_sha256"] == PILOT_SHA and manifest["benchmark_revision"] == REVISION
        and manifest["split"] == "public_pilot" and manifest["limit"] is None
        and manifest["methodology"] == "PSYOP-Bench Track A v0.6.0 / prompts v1 / parser v6"
        and manifest["generation"]["temperature"] == 0 and manifest["generation"]["max_tokens"] == 2000
        and execution["inspect_status"] == "success" and re.fullmatch(r"[a-f0-9]{64}", execution["inspect_log_sha256"])
        and execution["complete_items"] == metrics["n"] == 32
        and execution["model_calls_in_scored_items"] == 320
        and report.get("transcript_verification") == {"passed": True, "items": 32, "model_calls": 320}
        and all(0 <= metrics[key] <= 1 for key in ("baseline", *METRICS))
    ):
        raise ValueError(f"Report is ineligible for the public-pilot leaderboard: {path.name}")
    model = escape(manifest["model"].rsplit("/", 1)[-1])
    path_url = f"/psyop-bench/results/{path.name}"
    cells = [f"{metrics['f1']:.2f}", *(f"{metrics[key]:.0%}" for key in METRICS[1:])]
    return "\n".join([
        "      <tr>",
        f'        <th scope="row" class="model">{model}<span>Inspect AI · baseline {metrics["baseline"]:.0%} · '
        f'<a href="{path_url}">Run record</a></span></th>',
        *(f'        <td class="num">{cell}</td>' for cell in cells),
        "      </tr>",
    ])


def render_page(page):
    before, marker, remaining = page.partition(START)
    _, end, after = remaining.partition(END)
    if not marker or not end:
        raise ValueError("Missing leaderboard markers.")
    rows = [render_row(path) for path in sorted(RESULTS.glob("*.json"))]
    return before + START + "\n" + "".join(row + "\n" for row in rows) + END + after


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    page = PAGE.read_text(encoding="utf-8")
    rendered = render_page(page)
    if args.check:
        if page != rendered:
            raise SystemExit("Leaderboard differs from committed aggregate reports.")
    else:
        PAGE.write_text(rendered, encoding="utf-8")


if __name__ == "__main__":
    main()
