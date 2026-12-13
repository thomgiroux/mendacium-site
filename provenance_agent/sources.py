"""Bounded official repository lookups for Mendacium Provenance."""
from hashlib import sha256
import json
from pathlib import Path
import re
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from xml.etree import ElementTree

HUB = "huggingface.co"
APPROVED_HOSTS = {
    HUB, "cdn-lfs.huggingface.co", "cdn-lfs-us-1.huggingface.co", "cdn-lfs-eu-1.huggingface.co",
    "cas-bridge.xethub.hf.co", "us.aws.cdn.hf.co", "www.govinfo.gov", "dataverse.harvard.edu", "zenodo.org",
}
RELEASES = {
    "LeTG/congress-psyop-dataset": ("261238e47f1c45f83088fd1ae5e4a9150bd27a94", "cc0-1.0", ("train.jsonl", "test.jsonl")),
    "LeTG/multilingual-psyop-100k": ("9d6127f57744e615f62328fdabe8968eebdc6706", "cc-by-4.0", ("train.jsonl", "test.jsonl")),
    "LeTG/psyop-bench": ("ce7c70280e358f95675768741c6517411227c185", "cc-by-4.0", ("data/track_a_dev.jsonl",)),
}
MULTILINGUAL_PARQUET = ("data/train-00000-of-00001.parquet", "data/test-00000-of-00001.parquet")
BENCHMARK = "LeTG/psyop-bench"
CONGRESS = "LeTG/congress-psyop-dataset"
MULTILINGUAL = "LeTG/multilingual-psyop-100k"
GOVINFO_POLICY = "https://www.govinfo.gov/about/policies"
GOVINFO_CATALOG = "https://www.govinfo.gov/sitemap/CREC_sitemap_index.xml"
HARVARD_SEARCH = "https://dataverse.harvard.edu/api/search?q=parliamentary&type=dataset&per_page=5"
GRANULE = re.compile(r"(CREC-\d{4}-\d\d-\d\d)-pt\d+-Pg[A-Z0-9]+(?:-\d+)?")
DATAVERSE_DOI = re.compile(r"10\.7910/DVN/[A-Z0-9]+", re.I)
ZENODO_DOI = re.compile(r"10\.5281/zenodo\.(\d+)", re.I)


def digest(data):
    return sha256(data).hexdigest()


def allowed(url):
    target = urlsplit(url)
    return (target.scheme == "https" and target.hostname in APPROVED_HOSTS
            and not target.username and not target.password and target.port in (None, 443))


class ApprovedRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # Institutional paths may resolve to a pinned Hub blob CDN. No auth follows redirects.
        if not allowed(newurl):
            raise ValueError("Redirect left the approved repository hosts")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class RepositoryClient:
    def __init__(self, max_requests=60, max_bytes=160_000_000):
        self.requests = self.bytes_read = 0
        self.max_requests, self.max_bytes = max_requests, max_bytes
        self.opener = build_opener(ApprovedRedirects())

    def fetch(self, url, limit=2_000_000):
        if not allowed(url):
            raise ValueError("URL is outside the approved repository hosts")
        if self.requests >= self.max_requests:
            raise RuntimeError("Repository request budget exhausted")
        self.requests += 1
        with self.opener.open(Request(url, headers={
            "User-Agent": "Mendacium Provenance/0.1 (dataset integrity audit)",
        }), timeout=25) as response:
            budget = min(limit, self.max_bytes - self.bytes_read)
            if budget <= 0 or int(response.headers.get("Content-Length", "0")) > budget:
                raise RuntimeError("Repository response exceeds the download budget")
            data = response.read(budget + 1)
            self.bytes_read += len(data)
            if len(data) > budget:
                raise RuntimeError("Repository response exceeds the download budget")
            return data

    def json(self, url, limit=2_000_000):
        return json.loads(self.fetch(url, limit))

    def release(self, dataset, directory):
        rev, license_id, paths = RELEASES[dataset]
        api = f"https://{HUB}/api/datasets/{dataset}/revision/{rev}"
        record = self.json(api)
        if (record["id"] != dataset or record["sha"] != rev or record.get("private") or record.get("gated")
                or record.get("cardData", {}).get("license") != license_id):
            raise ValueError(f"Unexpected Hub metadata for {dataset}")
        files = self.release_files(dataset, paths, directory)
        result = {"dataset": dataset, "revision": rev, "dataset_license": license_id, "metadata_url": api,
                  "files": [receipt for _, receipt in files]}
        if dataset == MULTILINGUAL:
            card_url = f"https://{HUB}/datasets/{dataset}/raw/{rev}/README.md"
            card = self.fetch(card_url, 250_000)
            result["card"] = {"url": card_url, "sha256": digest(card), "declared_split_counts": declared_counts(card)}
        return result, files

    def release_files(self, dataset, paths, directory):
        revision = RELEASES[dataset][0]
        files = []
        for path in paths:
            url = f"https://{HUB}/datasets/{dataset}/resolve/{revision}/{path}"
            data = self.fetch(url, 130_000_000)
            local = Path(directory) / (dataset.split("/")[1] + "-" + path.replace("/", "-"))
            local.write_bytes(data)
            files.append((local, {"path": path, "url": url, "sha256": digest(data), "bytes": len(data)}))
        return files


def declared_counts(card):
    # The Hub card uses YAML front matter. Read only the two scalar counts
    # from the dataset_info.splits block; a changed layout remains unknown.
    front = card.decode("utf-8").split("---", 2)
    if len(front) != 3 or front[0].strip():
        return {}
    matches = re.findall(r"^  - name: (train|test)\n(?:    [^\n]+\n)*?    num_examples: (\d+)$", front[1], re.M)
    return {key: int(value) for key, value in matches}


def license_id(uri):
    if not isinstance(uri, str):
        return None
    normalized = uri.removeprefix("https://").removeprefix("http://").rstrip("/")
    return {
        "creativecommons.org/licenses/by/4.0": "CC-BY-4.0",
        "creativecommons.org/publicdomain/zero/1.0": "CC0-1.0",
    }.get(normalized)


def corpus_terms(client, doi):
    """Read a corpus-level license from its original repository metadata."""
    if DATAVERSE_DOI.fullmatch(doi):
        url = "https://dataverse.harvard.edu/api/datasets/:persistentId?" + urlencode({"persistentId": "doi:" + doi})
        raw = client.fetch(url)
        data = json.loads(raw)["data"]
        version = data["latestVersion"]
        terms = version.get("license") or {}
        return {"url": url, "sha256": digest(raw), "license": license_id(terms.get("uri")),
                "observed_license": terms.get("uri"), "version": version.get("versionNumber"),
                "scope": "repository_corpus"}
    match = ZENODO_DOI.fullmatch(doi)
    if match:
        url = "https://zenodo.org/api/records/" + match[1]
        raw = client.fetch(url)
        metadata = json.loads(raw)["metadata"]
        observed = (metadata.get("license") or {}).get("id")
        return {"url": url, "sha256": digest(raw),
                "license": {"cc-by-4.0": "CC-BY-4.0", "cc-zero": "CC0-1.0", "cc0-1.0": "CC0-1.0"}.get(observed),
                "observed_license": observed, "version": metadata.get("version"),
                "scope": "repository_corpus"}
    return {"scope": "unresolved_locator", "license": None}


def discover(client):
    candidates, errors = [], []
    try:
        raw = client.fetch(GOVINFO_CATALOG, 100_000)
        entries = [el.text for el in ElementTree.fromstring(raw).iter() if el.tag.endswith("}loc")]
        for url in sorted(set(entries), reverse=True):
            if not re.fullmatch(r"https://www\.govinfo\.gov/sitemap/CREC_\d{4}_sitemap\.xml", url or ""):
                continue
            candidates.append({
                "title": "Congressional Record annual archive " + url.rsplit("_", 2)[1], "candidate_url": url,
                "discovery_url": GOVINFO_CATALOG, "discovery_sha256": digest(raw),
                "rights_evidence_url": GOVINFO_POLICY,
                "status": "human_review_required", "proposed_action": "Sample official granules and document any third-party material and reuse terms.",
            })
            if len(candidates) == 3:
                break
    except (OSError, ValueError, RuntimeError, ElementTree.ParseError) as error:
        errors.append({"source": GOVINFO_CATALOG, "error": type(error).__name__})
    try:
        raw = client.fetch(HARVARD_SEARCH, 150_000)
        for item in json.loads(raw)["data"]["items"]:
            doi = item.get("global_id", "").removeprefix("doi:")
            title = item.get("name", "")
            if (not DATAVERSE_DOI.fullmatch(doi) or not re.search(r"\b(?:parliament\w*|congress\w*)\b", title, re.I)
                    or not re.search(r"\b(?:debates?|speeches|speech|transcripts?|voting)\b", title, re.I)):
                continue
            try:
                terms = corpus_terms(client, doi)
            except (OSError, KeyError, ValueError, RuntimeError) as error:
                errors.append({"source": "doi:" + doi, "error": type(error).__name__})
                continue
            if terms["license"]:
                candidates.append({
                    "title": item["name"], "candidate_url": "https://doi.org/" + doi,
                    "discovery_url": HARVARD_SEARCH, "discovery_sha256": digest(raw),
                    "rights_evidence": terms, "status": "human_review_required",
                    "proposed_action": "Confirm public-record origin, record-level locators, and redistribution rights before an intake proposal is approved.",
                })
    except (OSError, KeyError, ValueError, RuntimeError) as error:
        errors.append({"source": HARVARD_SEARCH, "error": type(error).__name__})
    return candidates, errors


def granule_url(identifier):
    match = GRANULE.fullmatch(identifier or "")
    return (f"https://www.govinfo.gov/content/pkg/{match[1]}/html/{identifier}.htm"
            if match else None)
