For daily Gemini and Mistral annotations, see [Forge 0.2 QA](QA.md) and Forge_QA.ipynb. The separate synthetic study below remains at version 0.1.

# Mendacium Forge 0.1

Forge checks a local export after collection. It has no sync, upload, deletion, remote training or Colab scheduling step. It does not need your processed ID list. Keep the original files and your daily process unchanged.

## Start locally

Download the toolkit and unzip it. Open Terminal in the folder containing forge, sentinel and atlas04. Install Python 3.11+ and Node.js 22+ first. On Windows use py in place of python3. From the repository root the same commands work.

    python3 -m forge --out forge-runs/first

To read Parquet, install PyArrow in a local environment first. JSONL needs no extra Python package.

    python3 -m venv .venv
    source .venv/bin/activate
    python3 -m pip install pyarrow==20.0.0
    python3 -m forge --train "/path/train.parquet" --validation "/path/dev.jsonl" --test "/path/test.jsonl" --out forge-runs/check1

Replace the paths and omit unused flags. Repeat a flag for shards. For a file with a split column use --mixed instead. Use train, validation or test values. If two files represent the same data in different formats, check them in separate runs to avoid double counting. Use a new output folder every time. Process trusted local exports only. Avoid cloud-synced output folders. Reports contain sensitive aggregate counts and row references. No network access is needed after installation.

## Your columns

Use text and chunk_id (or id). For one label use label, confidence between 0 and 1 and annotator_model. For Congressional records use a labels list and id. Use the exact names from provenance_agent/audit.py. Missing or unknown labels, missing confidence or model for single labels, duplicated labels, none combined with tactics, split conflicts and missing sources are flagged. Optional source_url, source_id or granule_id indicates a locator only. A valid shape cannot prove correct attribution or reuse rights. No imported record is cleared for release.

The JSONL reader counts invalid lines. The Parquet reader streams batches. An on-disk SQLite index keeps digests and first-seen annotation metadata in temporary storage. Reserve free temporary disk space proportional to distinct text and ID counts. An engineering fixture of 814,001 short generated records took about 20 seconds on one test machine. This is neither a throughput guarantee nor an audit of a private dataset.

Forge uses Provenance normalization and checks against the bundled public PSYOP-Bench fingerprints. Supply --benchmark local.jsonl or a Parquet file to replace that small reference set with your own. Provide excerpt or text and optional source_id, chunk_id or id. The reference set must fit in memory. Matching source IDs, exact normalized text and 12 consecutive words are review signals. Common phrases can match and paraphrases can escape. No hidden benchmark is included. Duplicates and inconsistent labels are compared with the first occurrence. Repeated rows can count under several flags. A renamed source without shared words can evade the check.

## Read your outputs

* audit.md and audit.json cover all input shards. A sample like 0:14 means the fourteenth row of file zero in the input manifest. At most 12 examples per flag are listed. The training skew divides largest by smallest positive label count. Missing classes are shown separately as zeros. Counts describe annotations, including duplicates, not distinct approved samples.
* review.json proposes two fictional contexts per label below the median positive training count, including absent labels in observed taxonomies. Only structurally valid training annotations guide this choice. A label is a review question. Sentinel's current phrase rules cannot independently establish a persuasion tactic. No such prompt enters training. Neither file names nor original passages are copied. No input files means no private audit or review outputs.
* experiment.json stores all seeds, weights, missed case IDs and Atlas snapshot digest. report.md summarizes them. Compare with the shipped files using the same runtime. The study runs independently of private data.
* candidate/ contains a draft Hugging Face dataset card and train, validation and test JSONL files. Use a local datasets installation with load_dataset("json", data_files={"train":"candidate/train.jsonl"}) from the output folder. manifest.json records file digests. Only verified fictional position labels are included. Human review of the labels, overlap, rights and terms is required before release. Never publish the whole run folder.

## Research scope

The frozen design is in protocol.md. Atlas supplies only aggregate failure counts to the generator. The left/right classifier is trained by stochastic gradient descent on Sentinel's word and bigram features, then fine-tuned from the same checkpoint with either ordinary or balanced supplemental examples. It is a new small classifier, separate from the live product. The task asks for the position of a matching file or trusted reading. It cannot measure conversational reasoning. A separate JavaScript checker reconstructs the synthetic label from the text before fitting. This checks a closed vocabulary, not real-world truth.

All seeds and both tasks showed the same outcome. The original model was already perfect on familiar terms in a different layout. All arms achieved 50% on new terms. Rebalancing offered no measured gain. Item numbers are stripped by the feature extractor, so many examples share an identical representation. Repeated items and seeds do not supply independent statistical evidence. The public cases are now regression checks. New claims require unseen templates and independently held-out records.
