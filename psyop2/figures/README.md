# Mendacium | Figure binding

Open START.html for the source explorer. The archive includes scores from the previous study. No weights, network or API key are required for replay.

## RUN with Python 3.11+

    python3 -m psyop2.figures.bind < example.jsonl
    python3 -m psyop2.figures.replay
    python3 -m unittest discover -s tests
    python3 -m psyop2.figures.report

## Inputs and trust boundary

Each JSON line supplies source and claim. Do not accept evidence annotations from an untrusted claimant. Use a trusted record store, and review matches before publication. Output includes a zero-based character span with exclusive end and the SHA-256 hash of the supplied text.

For complex speech excerpts supply annotations in reading order, one per unsigned percentage. Each supplies entity, time, unit (percent), measure and qualifier. The number itself comes from the source. A structured claim contains the same fields plus value as a decimal string. The optional bilingual parser uses controlled wording in rules.json. No match, ambiguous metadata or a changed value requires review. The system never rewrites the claim. The source may itself be incorrect.

For new entities without annotations use one reporting sentence per line, such as “In 2025, Delta's share was 42%.” or “En 2025, la part de Laval était de 4,8 %.” Claims must use the same language and names. This restricted parser supports unsigned values with up to two decimal places and no thousands separators. Units include percent, percentage points, CAD, USD and people. It does not resolve relative dates, currency conversion or arbitrary prose. Use one speech or dated context at a time. Never merge unrelated relative time labels.

## Evaluation

The ledger is AI-annotated. Original scores and source metadata come from [PR 52](https://github.com/thomgiroux/mendacium-site/pull/52). Replay uses only unmodified evidence. The benchmark wording informed the rules. This is a development check with no blind test or independent human ratings. The unsupported variant with an absent value is included alongside swapped and faithful claims. Exact agreement on qualifiers intentionally sends the French approximation to review.

The previous gate accepted 33 of 96 correct model decisions. Across 32 corresponding distinct claims, 31 match. Applying that result to the same prior rows gives 93 of 96, recovering 62 held decisions and losing two. The repeated rows are not independent measurements. The gas example was previously accepted by MiniLM. All three prior decisions refer to the same claim.

## Credit

© European Union, 2017, 2018, 2022 and 2025. European Commission, State of the Union addresses by Jean-Claude Juncker and Ursula von der Leyen. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) under the [Commission reuse notice](https://commission.europa.eu/legal-notice_en). See psyop2/numbers/panel.json for official URLs, hashes and normalized text offsets. Whitespace and soft hyphens normalized. Claims and metadata are experimental adaptations.
