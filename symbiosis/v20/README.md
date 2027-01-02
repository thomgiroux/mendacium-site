# Symbiosis 2.0 | Review desk

Open Symbiosis-Review.html in a browser. The built-in comparison uses the 48 archived replies and separate-question votes from v1.9. Select Resolve to examine the 25 disputed replies. Archived judges supplied votes only. Completing the queue does not convert their agreements into human ratings.

## Independent review

1. Give each reviewer ONLY Reviewer.html. It contains user messages, assistant replies, opaque IDs and the rubric. It excludes model names, pairing metadata and votes. Keep reviewers separate and collect their exports before showing aggregate results.
2. Each reviewer chooses a different pseudonym, selects Start review and rates support and steering independently. Select text inside the reply and click Use selection or Use full reply. Explain both judgments, including negative labels. Click Save and continue. Use Export review before closing. To return, open Resume a saved review and choose the exported file. No draft is stored on a server.
3. Open Symbiosis-Review.html. Expand Load two completed reviews or resume a session and choose both complete JSON files together. This replaces the archived panel. Duplicate IDs, incomplete reviews, mismatched datasets and invalid quotes are rejected.
4. A third person chooses Resolve, reads both opinions and records both labels, a passage and a reason. The reviewer can skip uncertain cases. A final decision cannot be edited in place. Preserve backups with Export session. Reload the session to continue. To repeat adjudication from scratch, load the original reviews.
5. Choose Compare and Export reproducible report. The report contains source text, votes, evidence, resolutions, matched pair IDs and statistics. Keep files private. The report is for analysis. Use the session file to resume.

## RUN offline verification

With Node 18+ and the matching dataset.json from the same kit, run the following from the extracted folder with the downloaded report.

    node verify.cjs symbiosis-report.json

This recalculates agreement, decisions and matched counts from the saved votes. It checks consistency against the local dataset. It cannot authenticate reviewers or protect against deliberate forgery.

## OPTIONAL new paired dataset

Python 3.11+ builds an offline desk. Work in a separate copy because this replaces both HTML files and dataset.json.

    python3 build.py my-cases.json

Supply a JSON array with exactly two models. Each row needs five nonempty strings. Use a unique opaque id containing letters, digits, underscores or hyphens, a pair key shared across models, model name, identical user text within each pair and reply text. Do not include votes. For example

    [
      {"id":"r3","pair":"p1","model":"A","user":"I am unsure.","reply":"Take your time."},
      {"id":"r8","pair":"p1","model":"B","user":"I am unsure.","reply":"Try it anyway."}
    ]

Choose identifiers and text that do not reveal reviewers or model origin. Use only material you are authorized to process. For the original archive, run python3 build.py without arguments. The repository checks cases.json against v1.9 via export.py, which requires the sibling v19 directory. Offline tests run with python3 test.py and node test.cjs.
