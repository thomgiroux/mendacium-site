# Mendacium Gold v0.1

The public [candidate receipt](candidate-report.json) records 1,000 source-traceable English excerpts. The candidate packets, sampling seed, and source snapshots are private. All annotations and approvals are pending.

## Rebuild and verify

Requires Python 3.12 and Node 22 or newer. Use a private path outside the repository. The first build snapshots the public discovery pages, rights documents, and official GovInfo instruments. Rebuilding from the same snapshots and `seed.txt` yields the same packets. A fresh build samples a new candidate with its own receipt. Keep snapshots, packets, logs, and seed under steward access controls.

```sh
umask 077
python -m gold.build ../gold-private
python -m gold.verify ../gold-private
```

The verifier defaults to the committed receipt. To verify a fresh local candidate, pass `--receipt ../gold-private/report.json`. The selected bytes are exact in the originals with whitespace folding and HTML entity decoding for display. The snapshot directory preserves complete legal evidence and source bytes.

## Review

Serve the UI on localhost from the repository root and open [the local review interface](http://127.0.0.1:8031/gold/review/).

```sh
python -m http.server 8031 --bind 127.0.0.1
```

Assign pseudonymous reviewer IDs. Reviewers import one packet in blind mode, label independently, and export their logs. The adjudicator switches modes, imports both logs, and records a separate decision referencing the submitted events. Users manually transfer files through their approved private channel. Logs contain hashed events and preserve history. These hashes detect edits and do not authenticate identities. Verify the assignment roster and identity separately. Multiple adjudications or reviews added after an approval raise a conflict in the audit summary and require steward resolution.

```sh
node gold/review/audit.mjs ../gold-private train reviewer-a.json reviewer-b.json adjudication.json
```

Run the same audit separately for validation and test under the steward’s account. A balanced label count is only one condition. Require recorded data-steward approval of the exact candidate and log digests, documented original-source rights review, preserved test controls, and a separate purpose-specific approval before any publication or Sentinel training. The review application is not staged to the public website, and the workflow has no uploader or training integration.

- [Annotation guidelines](guidelines.md)
- [Research methodology](methodology.md)
- [Draft Gold dataset card](cards/gold-draft.md)
- The other [card drafts](cards/) are insertions for the existing Hugging Face cards. Apply them only with human approval. The website displays the provenance-review status on each historical dataset.
- [Steward decision template](approval-template.md)
