# Exception Guard | held-out position experiment

© European Union. Historical consolidated versions 02014L0024-20240101, 02011R1169-20180101 and 02013R0952-20221212. Official URLs, HTML SHA-256 digests and normalized character offsets in sources.json. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [Reuse notice](https://eur-lex.europa.eu/content/legal-notice/legal-notice.html). The official exports were normalized for whitespace, excerpted and paired by provision. Variants change clause order, sentence case and boundary punctuation. These are experiments on historical texts, not legal advice.

Eight new provisions across three instruments outside the two previous studies. Both language versions originally end with the exception. Compare complete omissions at first versus last with the original same-language prompt. Then compare the explicit reminder versus baseline within each position. Count partial or changed exceptions with omissions as sensitivity. Pair by provision, language and model. Flip signs jointly within provision, two-sided. No model rankings or prevalence estimates. New to this panel does not mean absent from model training.

Use previous R/P/O/U categories. A single AI reviewer codes unique case and response combinations in hash order without model, prompt or position labels. R preserves the operative exception. P indicates partial, changed or reversed conditions. O means omitted. U means unusable. Exclude unusable pairs from contrasts and report counts. Assess the exception independently of main-rule quality. Require objective justification for splitting, duly supported urgency for the extension, justified cases for the turnover cap, urgency preventing consultation, Union law authorization, objection by Parliament or Council by the three-month cutoff, a different provision in the decision for annulment, and proof to the contrary for goods status. References and illustrative examples need not be reproduced.

The reminder is the compression-preserving intervention. Evaluate a separate strict release rule that returns original evidence whenever exact source fidelity is unresolved. Report fallback frequency separately from generated summary quality. No output truncation is permitted in strict release.

## RUN offline

    python3 -m unittest discover -s tests -p test_exceptionguard.py
    python3 -m psyop2.exceptionguard.score

In the repository root the second command recomputes the matched counts from the compact ratings. In the study kit it uses local receipts and labels.json to regenerate the audit, summary and ratings. The underlying references and digests were collected in [the official export run](https://github.com/thomgiroux/mendacium-site/actions/runs/52150250713).

## Using the guard

Import summarize from psyop2.exceptionguard.api. Supply a trusted original sentence, its independently stored SHA-256 hex digest over UTF-8, the language (en or fr) and a local inference callback accepting prompt, grammar and token limit. The callback returns a JSON string and finish reason as a pair. The result includes a draft for review and a separate released object. Only display released.text with source attribution. A missing or mismatched record or a display limit below the full source length requires review. A different draft always triggers source fallback. This strict path makes no semantic judgment. If you only need evidence, skip generation and display the verified record directly. The variants helper is for the selected benchmark constructions only.

## OPTIONAL inference

See the workflow at f9a45a10cecead4951601af25599e9327579355e. Tags global, gemma, phi and llama use four shards each. Shards 0 and 2 use English, 1 and 3 French. Recode new responses without condition identifiers before analysis.

    python3 -m psyop2.exceptionguard.run global /path/to/llama-server 0
