"""Build the standalone notebook deterministically without cell outputs."""

from pathlib import Path
import json


def notebook():
    source = (
        Path(__file__)
        .with_name("qa.py")
        .read_text()
        .split('if __name__ == "__main__":')[0]
    )
    cells = []

    def add(kind, text):
        cell = dict(
            cell_type=kind,
            id=f"forge-{len(cells)}",
            metadata={},
            source=text.splitlines(True),
        )
        if kind == "code":
            cell.update(outputs=[], execution_count=None)
        cells.append(cell)

    add(
        "markdown",
        """# Mendacium Forge 0.2 • Offline annotation review
Run all cells to try fictional data. The next cell contains the complete program. No network requests, credentials, installs or Drive mounting. Python 3.11+ is recommended. Parquet needs an existing PyArrow installation.

For confidential data use local Jupyter or a local runtime. Hosted Colab processes files on Google infrastructure. Keep the notebook, manifest, outputs and backups private. Use a dedicated folder. This notebook never updates your ledger.""",
    )
    add("code", source)
    add(
        "markdown",
        """## Choose inputs
Leave DEMO on for a dry run. Otherwise set DEMO to False and edit the list below to use your local files. Give each annotation shard a separate entry. Remove unused entries. Choose either a finalized file or its raw checkpoint for a lane, not both. Provide all relevant days before interpreting missing IDs.
Use a new folder for changed inputs. Rerun with the same settings to resume after an interruption. Checkpoints commit one file at a time. Only specify actual run identifiers and revisions you can verify.""",
    )
    add(
        "code",
        """DEMO = True
PRIVATE = Path('forge-runs/private-qa')
FILES = [
    {'role':'ledger','path':'used_chunks_ledger.parquet'},
    {'role':'clean','path':'clean.parquet'},
    {'role':'gemini','path':'gemini_DAY.parquet','split':'train'},
    {'role':'mistral','path':'annotations.jsonl','split':'train'},
    {'role':'failures','path':'failures.jsonl'},
    {'role':'gold','path':'gold_labeled.parquet'},
]""",
    )
    add(
        "code",
        """if DEMO:
    import tempfile
    base = Path(tempfile.mkdtemp(prefix='forge-demo-'))
    result = audit(demo(base/'fixtures'),base/'qa')
else:
    result = audit(FILES,PRIVATE)
print('Fictional examples' if DEMO else 'Private inputs')
print(result['counts'])
print(result['issues'])""",
    )
    add(
        "markdown",
        """## Compare models
Only unique, valid pairs are compared. Agreement is not accuracy. A missing score means there was insufficient evidence. Details by language, tactic, model and confidence are in summary.json. Check reconcile.jsonl before considering any retry. review.jsonl lists issues by input and row. Never use the reconciliation plan as an automatic retry list.""",
    )
    add(
        "code",
        """for pair in result['agreement']:
    print({k: pair[k] for k in ['n','agree','agreement','kappa']})
for name,rows in result['groups'].items():
    print(name, len(rows), 'groups')""",
    )
    return (
        json.dumps(
            dict(
                nbformat=4,
                nbformat_minor=5,
                metadata=dict(
                    kernelspec=dict(
                        name="python3", display_name="Python 3", language="python"
                    )
                ),
                cells=cells,
            ),
            indent=1,
            ensure_ascii=False,
        )
        + "\n"
    )


if __name__ == "__main__":
    Path(__file__).with_name("Forge_QA.ipynb").write_text(notebook())
