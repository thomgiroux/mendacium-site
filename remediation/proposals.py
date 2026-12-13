"""Investigate the four reviewed expansion proposals without ingesting them."""
import json
from pathlib import Path
import re
from xml.etree import ElementTree

from provenance_agent.sources import GOVINFO_POLICY, RepositoryClient, corpus_terms, digest


def investigate(client):
    results = []
    policy = client.fetch(GOVINFO_POLICY)
    for year in (2024, 2025, 2026):
        url = f"https://www.govinfo.gov/sitemap/CREC_{year}_sitemap.xml"
        raw = client.fetch(url, 200_000)
        pattern = rf"https://www\.govinfo\.gov/app/details/CREC-{year}-\d{{2}}-\d{{2}}"
        packages = sorted({element.text for element in ElementTree.fromstring(raw).iter()
                           if element.tag.endswith("}loc") and re.fullmatch(pattern, element.text or "")})
        results.append({
            "proposal": f"Congressional Record annual archive {year}", "catalog": url,
            "catalog_sha256": digest(raw), "day_packages_observed": len(packages),
            "first_day_package": packages[0] if packages else None, "latest_day_package": packages[-1] if packages else None,
            "rights_policy": GOVINFO_POLICY, "rights_sha256": digest(policy),
            "disposition": "hold_for_granule_rights_review",
            "basis": "Official day packages were located. Redistribution approval must identify and trace each original federal contribution and exclude inserted third-party materials.",
        })
    doi = "10.7910/DVN/UXIBNO"
    terms = corpus_terms(client, doi)
    dataset = client.json(terms["url"])["data"]["latestVersion"]
    results.append({
        "proposal": "Dutch Parliamentary Voting Dataset", "doi": doi, "rights": terms,
        "files_observed": len(dataset["files"]), "disposition": "out_of_scope_for_speech_intake",
        "basis": "The repository describes voting behaviour data, including votes from 1922 to 2025. It can be investigated for structured vote metadata, but is outside this speech and transcript intake.",
    })
    return {"requires_human_approval": True, "ingested_records": 0, "findings": results}


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    with args.out.open("x", encoding="utf-8") as stream:
        json.dump(investigate(RepositoryClient()), stream, indent=2)
        stream.write("\n")
