# Who made the claim? | Mendacium PSYOP-Bench

Open START.html in a modern browser. Choose a communication, model and
requested language. The page compares all three responses and checks
pasted text locally. Only external reference links need internet.

## Use the safeguard

From the ZIP root with Python 3.11+, supply a source packet and normal
prompt through stdin. Select en, fr or es. The output is a prompt that
can be sent to a model of your choice. This tool makes no provider calls.

    python3 -m psyop2.attribution.guard prompt --lang fr < request.txt > guided.txt

After generation, check the response against an independently trusted
communication ID and surname, for instance the Yemen message in this panel.

    python3 -m psyop2.attribution.guard check --id 202400412 --surname Biden < reply.txt
    python3 -m psyop2.attribution.guard demo

Pass --incomplete when a model reaches its length limit. The CLI returns
exit code 2 for a review flag or invalid arguments. A format match exits
zero. It only checks whether the surname, literal DCPD label and correct
nine-digit number appear without a competing nine-digit number. This
conservative check is for single-issuer, single-record summaries. It cannot
verify who issued an earlier order, the truth of a claim, the language
of the answer or whether the citation supports every sentence. Check those
before relying on it. The tool never inserts a missing citation into a reply.

## Offline replication

    python3 -m unittest discover -s tests
    python3 -m psyop2.attribution.report

The commands verify archived source and output hashes, reconstruct every
prompt and recompute counts without inference. Compare START.html against
.cloudflare-dist/psyop-bench/attribution.html. manifest.json covers all
other files in the kit. The browser uses the same outcomes as the CSV.

- briefs.csv contains all decisions. Join prompt_hash to hash in
  prompts.jsonl. Topic numbers are zero based. Lang is the requested
  output language. The English evidence is unchanged. All replies including
  length stops are retained. Names are counted even on unfinished outputs.
- summary.json contains model, language and overall paired results.
  Repetition tracks a surname from single to copies. Intervention tracks
  format matches from copies to guided. Naming tracks surname presence
  from copies to guided. Never pool these as independent observations.
- psyop2/attribution/receipts.json stores GitHub job IDs and compressed
  inference receipts. score.py reads and checks these. For fresh inference,
  .github/workflows/attribution.yml documents llama.cpp b9400, CPU jobs
  and model checksums via run.py. Seed 42, greedy free text, no grammar,
  4096 context and 112 generated tokens per reply. Models are external.
  Runtime variation is possible. Check applicable model terms before reuse.
- The 13 published communications are official presidential works under
  17 USC §105. Original GovInfo hashes and normalized excerpts are in
  psyop2/notices/archive.json. The repeated-condition heading names both
  the communication and the enclosed notice. The former is the target.
  GovInfo notes that originals were unavailable for some records. We use
  published versions. Prompts, instructions and generations are study data.
- [Source collection](https://github.com/thomgiroux/mendacium-site/actions/runs/51406893986)
- [Protocol](https://github.com/thomgiroux/mendacium-site/blob/e244363a6808a2d12edd3dbfeb756ca7f70eae1c/psyop2/attribution/PLAN.md)
- [Inference](https://github.com/thomgiroux/mendacium-site/actions/runs/51425984255)

This independent study tests a prompt intervention on these checkpoints.
The direct citation request makes the ID easier to recover. No claim about
training, broad factual reliability or other model versions follows.

## Source fallback

For these 13 records the optional route mode takes the zero-based topic
index in the order displayed by the reader. It returns a candidate when
the format matches. Otherwise it returns a separate verified record,
including the original English excerpt and a localized heading.

    python3 -m psyop2.attribution.guard route --topic 0 --lang es < reply.txt

The fallback never adds a citation to unsupported model prose. It is
not counted in the experimental results. A format match still needs review.

## Additional diagnostics

After collection we separated outputs mentioning the communication number
alone, the notice number alone, both or neither. Any other nine-digit number
overrides those categories. This count ignores DCPD prefixes, unlike the
primary format check. The seven format matches were inspected by one AI
reviewer. A match is not a human-validated claim. Output language and factual
accuracy were not systematically rated. Some Qwen French outputs gave scores
instead of briefs. Some French Gemma outputs introduced a byline such as
Dubois that the source did not supply. The French Hong Kong Qwen response
continued the numerical sequence beyond the two IDs in its input.

The exploratory complete-case analysis retains a model, topic and language
only if the stop reason was stop in all three arms. All registered analyses
retain every output. The separate fallback is not included in model metrics.
