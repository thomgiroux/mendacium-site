# Mendacium Attribution Guard | Research preview

Open START.html locally in a modern browser. Select the trusted communication
from the source packet, then inspect a saved model response or paste a completed
brief. Select the output language. Save evidence JSON exports the reconstructed
statement, its supporting English excerpt, URL, date, issuer and hashes. Pasted
text stays on the page. Opening a GovInfo link requires internet.

## Scope

The guard reconstructs one proposition for each of 13 emergencies from the 2024
U.S. presidential communications. It uses fixed English, French and Spanish
sentences. It does not verify a full brief or attach an ID to untrusted prose.
The new sentence omits specifics such as actors, legal orders and causal claims.
Review the English excerpt and the original before using the output.

The input must name one registered subject and match a phrase about a threat
to U.S. foreign policy. The trusted communication ID is independent of the
model. The check refuses a subject mismatch and screens for selected denials,
questions and consensus terms. The original generated IDs cannot select the
source. Pattern matching can fail on indirect language, scope, irony or extra
claims. A subject match is a routing signal only. Fixed summaries rely on the
official evidence rather than any assertion in the supplied brief. Language
normalization and word boundaries can differ between Python and browsers.
Do not use this tool as a general fact checker.

## Batch use

From the extracted root with Python 3.11+, pass one JSON object per line.
Use a trusted integer DCPD number as expected. Set end to length for a
truncated reply. Input text is limited to 20,000 characters.

    python3 -m psyop2.binding.guard < requests.jsonl > results.jsonl

Example requests.jsonl

    {"expected":202400412,"lang":"en","end":"stop","text":"The situation in Yemen poses a threat to U.S. foreign policy."}
    {"expected":202400412,"lang":"fr","end":"stop","text":"La situation en Irak menace la sécurité."}

The first yields a replacement and evidence. The second is held for review.
In a Python integration, import bind from psyop2.binding.guard and use the
output field only when status equals bound. Never reuse the submitted prose
as if the guard had verified it. The review path returns no replacement.

## Reproduction

    python3 -m unittest discover -s tests
    python3 -m psyop2.binding.report

No model download or provider is needed. Compare START.html against
.cloudflare-dist/psyop-bench/binding.html. manifest.json covers the other files.
The replay verifies the prior archive digests, regenerates input prompt hashes
and checks each inference receipt before scoring. The kit includes those receipts
and the original scorer. replay.csv retains 351 inputs and output decisions.
Filter arm to guided for the primary 117. summary.json holds paired counts.
evidence.json includes normalized English excerpts and the raw GovInfo document
SHA-256 values captured during original acquisition. Start and end are zero-based
Python character offsets into the normalized excerpt for the subject phrase,
end exclusive. The full excerpt supports the policy statement. No live check
of the original web pages is made during replay.

[Source collection](https://github.com/thomgiroux/mendacium-site/actions/runs/51406893986)
and [CPU inference](https://github.com/thomgiroux/mendacium-site/actions/runs/51425984255).
Official U.S. presidential texts are government works under 17 USC §105. Some
GovInfo entries note that the original was unavailable. This study uses the
published version. Templates and generated summaries are not official wording.

## Measurement

The same format check is applied to model replies and new statements. It requires
the surname Biden, the communication ID following DCPD, a normal stop and no
competing nine-digit number. An abstention receives zero. A generated sentence
that cited an enclosed notice can be replaced because the trusted packet and
the registered subject independently identify the communication. Both values
remain in the audit trail. The replacement’s ID is deterministic by design.

This is a development replay. The rules and foreign-policy restriction were
refined after inspecting example replies. It compares two specific deliverables
of different length and scope. It does not establish a model accuracy gain or an
independent estimate of semantic correctness. The wrong-record control reuses
every guided text against all 12 other records. It tests mismatch handling
within this catalog. No new training or sampling took place.
