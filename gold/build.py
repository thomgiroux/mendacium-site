"""Build a local, unlabeled Gold review pool from official GovInfo text."""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import hashlib
from html import unescape
import json
from pathlib import Path
import re
import secrets
from zipfile import ZipFile
from urllib.parse import urlencode, urlsplit
from urllib.request import urlopen

POLICY = "https://www.govinfo.gov/about/policies#copyright"
STATUTE = "https://www.govinfo.gov/link/uscode/17/105?link-type=html"
DEFINITION = "https://www.govinfo.gov/link/uscode/17/101?link-type=html"
API = "https://www.federalregister.gov/api/v1/documents.json"
YEARS = {2020: "train", 2021: "train", 2022: "validation", 2023: "validation",
         2024: "test", 2025: "test"}
QUOTAS = {"train": 300, "validation": 100, "test": 100}
TYPES = ("Proclamation", "Executive Order")
BENCHMARK = Path(__file__).resolve().parents[1] / "downloads/psyop-bench.zip"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def snapshot(url, cache):
    path = cache / digest(url.encode())
    if not path.exists():
        with urlopen(url, timeout=30) as response:
            if urlsplit(response.url).hostname != urlsplit(url).hostname:
                raise ValueError(f"unexpected redirect for {url}")
            data = response.read(4_000_001)
        if len(data) > 4_000_000:
            raise ValueError(f"source exceeded size limit: {url}")
        path.write_bytes(data)
    return path.read_bytes()


def listing(year, cache):
    args = [
        ("conditions[type][]", "PRESDOCU"),
        ("conditions[publication_date][gte]", f"{year}-01-01"),
        ("conditions[publication_date][lte]", f"{year}-12-31"),
        ("per_page", 1000),
    ] + [("fields[]", key) for key in ("subtype", "document_number", "publication_date")]
    url = API + "?" + urlencode(args)
    data = json.loads(snapshot(url, cache))
    if data["count"] != len(data["results"]):
        raise ValueError(f"discovery incomplete: {year}")
    return [item for item in data["results"] if item.get("subtype") in TYPES
            and re.fullmatch(r"20\d{2}-\d+", item["document_number"])]


def extract(raw, document):
    body = re.search(rb"<body>\s*<pre>(.*?)</pre>\s*</body>", raw, re.S | re.I)
    number = document["document_number"]
    if not body or not re.search(rb"\[FR Doc No: " + number.encode() + rb"\]", raw):
        return []
    # Match the signed instrument, excluding cover matter and anything after the signature.
    source = body[1].decode("utf-8")
    heading = re.search(r"^ +"+ document["subtype"] + r" \d+ of [A-Z].+$", source, re.M)
    signature = re.search(r"^ +(?:\(Presidential Sig\.\)|THE WHITE HOUSE,)", source, re.M)
    if not heading or not signature or heading.end() >= signature.start():
        return []
    source = source[heading.end():signature.start()]
    passages = []
    for match in re.finditer(r"(?m)(?:^|(?<=\n\n)) *\S[^\n]*(?:\n(?!\n)[^\n]+)*", source):
        literal = match[0]
        # Exclude quoted language, incorporated material, schedules, and tables.
        if (re.search(r'["“”‘`]|\[|<|\x00|\.{3}', literal)
                or any(re.search(r" {5,}", line.strip()) for line in literal.splitlines())
                or re.search(r"\b(?:annex|appendix|schedule|attachment|incorporated|as follows)\b", literal, re.I)):
            continue
        text = " ".join(unescape(literal).split())
        words = re.findall(r"[a-z0-9]+", text.lower())
        if not 40 <= len(words) <= 145 or not re.search(r"[.!?]$", text):
            continue
        offset = heading.end() + match.start()
        start = body.start(1) + len(body[1].decode("utf-8")[:offset].encode())
        passages.append((text, words, start, start + len(literal.encode())))
    return passages


def acquire(document, cache, rights):
    date, number = document["publication_date"], document["document_number"]
    if not re.fullmatch(r"20\d\d-\d\d-\d\d", date) or not re.fullmatch(r"20\d\d-\d+", number):
        raise ValueError("unexpected document locator")
    url = f"https://www.govinfo.gov/content/pkg/FR-{date}/html/{number}.htm"
    raw = snapshot(url, cache)
    records = []
    for text, words, start, end in extract(raw, document):
        text_sha = digest(text.encode())
        record = dict(id=digest(f"{number}:{start}:{text_sha}".encode()), text=text,
                      text_sha256=text_sha, language="en", split=YEARS[int(date[:4])],
                      stratum=document["subtype"], annotation_status="pending",
                      source=dict(url=url, publication_date=date, document_number=number,
                                  author="President of the United States (official capacity)",
                                  sha256=digest(raw), start_byte=start, end_byte=end,
                                  rights=rights))
        records.append((record, words))
    return records


def screen_benchmark(pool, archive):
    with ZipFile(archive) as zipped:
        examples = [json.loads(line) for line in zipped.read("track_a_items.jsonl").splitlines()]
    grams = set()
    for row in examples:
        words = re.findall(r"[a-z0-9]+", row["excerpt"].lower())
        grams.update(zip(*(words[i:] for i in range(12))))
    safe = [(row, words) for row, words in pool
            if not any(gram in grams for gram in zip(*(words[i:] for i in range(12))))]
    return safe, {"archive_sha256": digest(archive.read_bytes()), "public_track_a_items": len(examples),
                  "passages_withheld": len(pool) - len(safe)}


def select(pool, seed):
    seen = set()
    index = defaultdict(set)
    accepted = []
    counts = Counter()
    rejected = Counter()
    order = ("test", "validation", "train")
    pool.sort(key=lambda item: (order.index(item[0]["split"]),
                               digest((seed + item[0]["id"]).encode())))
    for row, words in pool:
        key = (row["split"], row["stratum"])
        if counts[key] >= QUOTAS[row["split"]]:
            continue
        normalized = " ".join(words)
        if normalized in seen:
            rejected["exact"] += 1
            continue
        shingles = set(zip(*(words[i:] for i in range(5))))
        shared = Counter(other for shingle in shingles for other in index[shingle])
        if any(n * 10 >= 7 * min(len(shingles), len(accepted[i][1])) for i, n in shared.items()):
            rejected["near"] += 1
            continue
        number = row["source"]["document_number"]
        if counts[number] >= 4:
            continue
        counts[number] += 1
        counts[key] += 1
        seen.add(normalized)
        for shingle in shingles:
            index[shingle].add(len(accepted))
        accepted.append((row, shingles))
    return [row for row, _ in accepted], rejected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="Private local directory for snapshots and review packets")
    args = parser.parse_args()
    cache = args.output / "snapshots"
    cache.mkdir(parents=True, exist_ok=True)
    policy = snapshot(POLICY, cache)
    law = snapshot(STATUTE, cache)
    definition = snapshot(DEFINITION, cache)
    for data, phrase in ((policy, b"Copyright protection under this title is not available"),
                         (law, b"work of the United States Government"),
                         (definition, b"official duties")):
        if phrase.lower() not in data.lower():
            raise ValueError("required legal evidence absent from official snapshot")
    rights = {"basis": "U.S. public domain, 17 USC §§ 101 and 105(a)",
              "evidence": [{"url": url, "sha256": digest(raw)} for url, raw in
                           ((POLICY, policy), (STATUTE, law), (DEFINITION, definition))],
              "human_approval": "pending"}
    documents = {doc["document_number"]: doc for year in YEARS for doc in listing(year, cache)}
    with ThreadPoolExecutor(max_workers=5) as executor:
        batches = list(executor.map(lambda doc: acquire(doc, cache, rights), documents.values()))
    pool = [entry for batch in batches for entry in batch]
    seed_file = args.output / "seed.txt"
    if not seed_file.exists():
        seed_file.write_text(secrets.token_hex(32), encoding="ascii")
    seed = seed_file.read_text(encoding="ascii")
    safe, benchmark = screen_benchmark(pool, BENCHMARK)
    selected, rejected = select(safe, seed)
    report = {"version": "0.1.0-rc.1", "documents_discovered": len(documents),
              "documents_with_eligible_passages": sum(bool(batch) for batch in batches),
              "eligible_passages": len(pool), "candidate_records": len(selected),
              "duplicates_rejected": dict(rejected), "benchmark_screen": benchmark,
              "sampling_seed_sha256": digest(seed.encode()), "rights_evidence": rights["evidence"],
              "counts": {}, "human_approved": 0, "annotation_status": "pending"}
    for split in QUOTAS:
        rows = [row for row in selected if row["split"] == split]
        packet = json.dumps(rows, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
        (args.output / f"{split}.json").write_text(packet, encoding="utf-8")
        report["counts"][split] = {"strata": Counter(row["stratum"] for row in rows),
                                   "documents": len({row["source"]["document_number"] for row in rows}),
                                   "sha256": digest(packet.encode())}
    (args.output / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
