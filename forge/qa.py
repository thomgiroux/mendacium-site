"""Forge 0.2. Offline audit only. Run in a private directory."""

import hashlib, json, math, sqlite3, unicodedata, re, sys, os
from collections import Counter, defaultdict
from pathlib import Path
from contextlib import closing

LABELS = "none appeal_to_fear false_dichotomy appeal_to_authority scarcity_urgency social_proof guilt_shame flattery_ingratiation gaslighting loaded_language appeal_to_tradition appeal_to_nature slippery_slope ad_hominem".split()
VERSION = "0.2.0"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1048576), b""):
            h.update(b)
    return h.hexdigest()


def read(p):
    if p.suffix.lower() == ".parquet":
        import pyarrow.parquet as pq

        with pq.ParquetFile(p) as f:
            for b in f.iter_batches(batch_size=2048):
                yield from b.to_pylist()
    elif p.suffix.lower() == ".jsonl":
        with p.open("rb") as f:
            for l in f:
                try:
                    yield json.loads(l)
                except (ValueError, UnicodeError):
                    yield None
    else:
        raise ValueError("Expected local Parquet or JSONL")


def string(x):
    return x.strip() if isinstance(x, str) else ""


def valid(x):
    return type(x) in (float, int) and 0 <= x <= 1


def batch_ok(raw, n):
    try:
        a = json.loads(raw)
        return (
            type(n) == int
            and n > 0
            and isinstance(a, list)
            and len(a) == n
            and all(
                isinstance(o, dict)
                and type(o.get("n")) == int
                and o.get("label") in LABELS
                and valid(o.get("confidence"))
                for o in a
            )
            and sorted(o["n"] for o in a) == list(range(1, n + 1))
        )
    except (ValueError, TypeError):
        return False


def digest(s):
    return hashlib.sha256(s.encode()).hexdigest() if s else ""


def item(r):
    x = r.get("chunk_id")
    return str(x).strip() if type(x) in (int, str) else ""


def context(r):
    text = " ".join(
        re.findall(
            r"\w+", unicodedata.normalize("NFKC", string(r.get("text"))).casefold()
        )
    )
    source = next(
        (
            str(r[k]).strip()
            for k in ("source_id", "document_id", "granule_id", "source_url")
            if type(r.get(k)) in (int, str) and str(r[k]).strip()
        ),
        "",
    )
    return digest(text), digest(source), string(r.get("language") or r.get("lang"))


def ingest(db, i, spec, path):
    role = spec["role"]
    for n, r in enumerate(read(path), 1):
        ref = f"{i}:{n}"
        if not isinstance(r, dict):
            r = {}
        key = item(r)
        if role == "responses":
            if not batch_ok(r.get("raw"), r.get("expected")):
                db.execute("insert into problems values(?,?)", (ref, "malformed_batch"))
            continue
        if not key:
            db.execute("insert into problems values(?,?)", (ref, "invalid_row_or_id"))
            continue
        if role in ("ledger", "failures"):
            db.execute("insert into ids values(?,?,?)", (role, key, ref))
            continue
        text, src, lang = context(r)
        label = r.get("label")
        if role in ("clean", "gold"):
            if role == "gold" and label not in LABELS:
                db.execute("insert into problems values(?,?)", (ref, "invalid_gold"))
                label = ""
            db.execute(
                "insert into refs values(?,?,?,?,?,?,?)",
                (key, role, text, src, lang, label if role == "gold" else "", ref),
            )
            continue
        model = string(r.get("annotator_model"))
        run = string(r.get("run_id")) or spec.get("run_id", "")
        rev = string(r.get("model_revision")) or spec.get("revision", "")
        split = string(r.get("split")) or spec.get("split", "unknown")
        c = r.get("confidence")
        reasons = []
        if label not in LABELS:
            reasons.append("invalid_label")
        if not valid(c):
            reasons.append("invalid_confidence")
        if not model:
            reasons.append("missing_model")
        elif ("gemini" in model.lower() and role != "gemini") or (
            "mistral" in model.lower() and role != "mistral"
        ):
            reasons.append("lane_mismatch")
        if spec.get("revision") and rev != spec["revision"]:
            reasons.append("revision_mismatch")
        if spec.get("model") and model != spec["model"]:
            reasons.append("model_mismatch")
        if r.get("run_id") and spec.get("run_id") and r["run_id"] != spec["run_id"]:
            reasons.append("run_mismatch")
        if spec.get("split") and split != spec["split"]:
            reasons.append("split_mismatch")
        for issue in reasons:
            db.execute("insert into problems values(?,?)", (ref, issue))
        db.execute(
            "insert into ann values(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (
                key,
                role,
                model,
                run,
                rev,
                split,
                text,
                src,
                lang,
                label if label in LABELS else "",
                c if valid(c) else None,
                ref,
                int(not reasons),
                string(r.get("pack_mode")),
            ),
        )


def write(path, rows):
    tmp = path.with_suffix(".tmp")
    with tmp.open("w", encoding="utf8") as f:
        for row in rows:
            f.write(json.dumps(row, sort_keys=True) + "\n")
    tmp.replace(path)


def audit(files, out):
    out = Path(out)
    out.mkdir(mode=0o700, parents=True, exist_ok=True)
    paths = [Path(s["path"]).resolve(strict=True) for s in files]
    if not (out / "private.sqlite").exists() and any(out.iterdir()):
        raise ValueError("Use an empty QA directory")
    if any(out.resolve() in p.parents for p in paths):
        raise ValueError("Separate input and QA directories")
    roles = {s["role"] for s in files}
    if (
        "ledger" not in roles
        or not roles.intersection({"gemini", "mistral"})
        or roles
        - {"gemini", "mistral", "failures", "clean", "gold", "ledger", "responses"}
    ):
        raise ValueError("Check manifest roles")
    manifest = dict(
        version=VERSION,
        labels=LABELS,
        files=[
            dict(
                {
                    k: s[k]
                    for k in ("role", "split", "model", "run_id", "revision")
                    if k in s
                },
                sha256=sha(p),
                format=p.suffix,
            )
            for s, p in zip(files, paths)
        ],
    )
    stamp = json.dumps(manifest, sort_keys=True)
    with closing(sqlite3.connect(out / "private.sqlite")) as db:
        db.row_factory = sqlite3.Row
        db.executescript("""
        create table if not exists meta(stamp);
        create table if not exists done(i primary key);
        create table if not exists ids(role,k,ref);
        create table if not exists refs(k,role,t,s,lang,label,ref);
        create table if not exists problems(ref,issue);
        create table if not exists ann(k,lane,model,run,rev,split,t,s,lang,label,c,ref,ok,pack);
        """)
        prior = db.execute("select * from meta").fetchone()
        if prior and prior[0] != stamp:
            raise ValueError("Inputs changed. Use a new QA directory.")
        if not prior:
            with db:
                db.execute("insert into meta values(?)", (stamp,))
        for i, (spec, path) in enumerate(zip(files, paths)):
            if db.execute("select 1 from done where i=?", (i,)).fetchone():
                continue
            with db:
                ingest(db, i, spec, path)
                if sha(path) != manifest["files"][i]["sha256"]:
                    raise ValueError("Input changed during read")
                db.execute("insert into done values(?)", (i,))
        db.executescript("""
        create index if not exists id_index on ids(role,k);
        create index if not exists a_index on ann(k,lane);
        create index if not exists r_index on refs(k);
        create temp table ledger as select k,count(*) n from ids where role='ledger' group by k;
        create unique index lk on ledger(k);
        create temp table outputs as select k,sum(ok) n from ann group by k;
        create unique index okk on outputs(k);
        create temp table context as select k,max(t) t,max(s) s,max(lang) lang,max(label) gold,
        count(distinct nullif(t,''))>1 or count(distinct nullif(s,''))>1 or count(distinct nullif(lang,''))>1 or sum(role='gold')>1 ambiguous
        from refs group by k;
        create unique index ck on context(k);
        create temp table data as select a.*,coalesce(nullif(a.t,''),b.t,'') txt,coalesce(nullif(a.s,''),b.s,'') src,
        coalesce(nullif(a.lang,''),nullif(b.lang,''),'unknown') language,b.gold,
        coalesce(b.ambiguous or (a.t!='' and b.t!='' and a.t!=b.t) or (a.s!='' and b.s!='' and a.s!=b.s) or (a.lang!='' and b.lang!='' and a.lang!=b.lang),0) mismatch,
        l.k is not null logged from ann a left join context b using(k) left join ledger l using(k);
        create index dk on data(k);
        create temp table duplicates as select k,lane,count(*) n,count(distinct label)>1 conflict from data group by k,lane;
        create unique index dup on duplicates(k,lane);
        create temp table inconsistent as select k from data group by k having count(distinct nullif(txt,''))>1 or count(distinct nullif(src,''))>1 or count(distinct nullif(language,'unknown'))>1;
        create unique index inc on inconsistent(k);
        create temp table flags(ref,issue);
        insert into flags select ref,issue from problems;
        insert into flags select ref,'duplicate_lane' from data join duplicates using(k,lane) where n>1;
        insert into flags select ref,'inconsistent_label' from data join duplicates using(k,lane) where conflict;
        insert into flags select ref,'context_conflict' from data where mismatch or k in inconsistent;
        """)
        db.execute(
            "insert into flags select ref,'unknown_split' from data where split not in ('train','test','validation')"
        )
        for field in ["k", "txt", "src"]:
            db.execute(
                f"""insert into flags select ref,? from data where {field} in
            (select {field} from data where {field}!='' and split!='unknown' group by {field} having count(distinct split)>1)""",
                ("split_overlap_" + field,),
            )
        db.executescript("""
        insert into flags select ref,'duplicate_text' from data where txt in (select txt from data where txt!='' group by txt having count(distinct k)>1);
        insert into flags select ref,'text_label_conflict' from data where txt in (select txt from data where txt!='' and ok group by txt,lane having count(distinct label)>1);
        insert into flags select ref,'gold_overlap' from data where split='train' and (gold is not null and gold!='' or txt in (select t from refs where role='gold' and t!='') or src in (select s from refs where role='gold' and s!=''));
        create index fi on flags(ref);
        create temp table paired as select g.k,g.model gm,m.model mm,g.rev gv,m.rev mv,g.label gl,m.label ml,g.ref gr,m.ref mr from data g join data m using(k)
        where g.lane='gemini' and m.lane='mistral' and g.ok and m.ok and not g.mismatch and not m.mismatch and g.k not in inconsistent
        and not exists(select 1 from duplicates d where d.k=g.k and d.n>1);
        create unique index pk on paired(k);
        insert into flags select gr,'disagreement' from paired where gl!=ml;
        insert into flags select mr,'disagreement' from paired where gl!=ml;
        """)
        return report(db, out, manifest)


def report(db, out, manifest):
    def count(query):
        return db.execute("select count(*) from " + query).fetchone()[0]

    def diff(a, b):
        return f"select k from {a} except select k from {b}"

    missing = diff("ledger", "outputs where n>0")
    unlogged = diff("outputs where n>0", "ledger")
    failures = diff("ids where role='failures'", "outputs where n>0")
    totals = dict(
        ledger_unique=count("ledger"),
        ledger_repeats=count("ids where role='ledger'") - count("ledger"),
        outputs=count("ann"),
        valid_unique=count("outputs where n>0"),
        ledger_without_valid=count("(" + missing + ")"),
        valid_without_ledger=count("(" + unlogged + ")"),
        unresolved_failures=count("(" + failures + ")"),
    )

    def plan():
        for status, query in [
            ("check_missing_shards", missing),
            ("check_unlogged_output", unlogged),
            ("check_failure", failures),
        ]:
            for row in db.execute(query):
                yield dict(chunk_id=row[0], action=status)

    write(out / "reconcile.jsonl", plan())
    matrix = defaultdict(Counter)
    for gm, mm, gv, mv, g, m, n in db.execute(
        "select gm,mm,gv,mv,gl,ml,count(*) from paired group by gm,mm,gv,mv,gl,ml"
    ):
        matrix[(gm, mm, gv, mv)][(g, m)] = n
    pairs = []
    for (g, m, gv, mv), table in matrix.items():
        n = sum(table.values())
        same = sum(table[l, l] for l in LABELS)
        chance = sum(
            sum(table[l, j] for j in LABELS) * sum(table[j, l] for j in LABELS)
            for l in LABELS
        )
        pairs.append(
            dict(
                gemini=g,
                mistral=m,
                gemini_revision=gv,
                mistral_revision=mv,
                n=n,
                agree=same,
                agreement=same / n,
                kappa=(n * same - chance) / (n * n - chance)
                if chance != n * n
                else None,
                confusion=[[x, y, v] for (x, y), v in table.items() if v],
            )
        )
    db.executescript("""
    insert into flags select ref,'low_confidence' from data where c<0.5;
    insert into flags select ref,'missing_context' from data where txt='' or src='' or language='unknown';
    insert into flags select ref,'incomplete_trace' from data where run='' or rev='' or model like '%latest%';
    insert into flags select ref,'missing_ledger' from data where not logged;
    create temp table reviewed as select ref,group_concat(distinct issue) issues from flags group by ref;
    create unique index ri on reviewed(ref);
    """)
    write(
        out / "review.jsonl",
        (
            dict(r)
            for r in db.execute("""select ref,k chunk_id,lane,model,run,rev,pack,label,c confidence,issues from reviewed left join data using(ref)
    order by case when issues like '%disagreement%' then 0 when c is null then 1 else 2 end,c,ref""")
        ),
    )
    # Never infer a provider version. Keep folds and model outputs separate.
    write(
        out / "eligible-for-review.jsonl",
        (
            dict(r)
            for r in db.execute("""select ref,k chunk_id,lane,model,run,rev,pack,src,txt,label from data join paired using(k)
    where split='train' and c>=0.8 and gl=ml and not exists
    (select 1 from data p left join reviewed r using(ref) where p.k=data.k and (p.c<0.8 or r.ref is not null)) order by ref""")
        ),
    )
    groups = {}
    for name, expr in [
        ("language", "language"),
        ("tactic", "coalesce(nullif(label,''),'invalid')"),
        ("model", "lane,model,rev"),
        (
            "confidence",
            "case when c is null then 'invalid' when c<0.5 then 'low' when c<0.8 then 'medium' else 'high' end",
        ),
    ]:
        rows = []
        for row in db.execute(f"""select {expr},count(*),sum(ok),avg(c),sum(issues is not null),
        sum(case when gold!='' and ok and not mismatch and k not in inconsistent and n=1 then 1 else 0 end),
        sum(case when gold=label and ok and not mismatch and k not in inconsistent and n=1 then 1 else 0 end)
        from data join duplicates using(k,lane) left join reviewed using(ref) group by {expr}"""):
            total, valid_n, mean, flagged, scored, hits = row[-6:]
            rows.append(
                dict(
                    group=list(row[:-6]),
                    rows=total,
                    valid=valid_n,
                    mean_confidence=mean,
                    flagged=flagged,
                    gold_n=scored,
                    gold_matches=hits,
                    gold_agreement=hits / scored if scored else None,
                )
            )
        groups[name] = rows
    with (out / "eligible-for-review.jsonl").open() as approved_file:
        eligible = sum(1 for _ in approved_file)
    write(
        out / "experiment-plan.json",
        [
            dict(
                version=VERSION,
                inputs=manifest,
                seeds=[17, 38, 91],
                lanes=["gemini", "mistral"],
                arms=[
                    "unmodified_checkpoint",
                    "matched_size_random",
                    "quality_filtered",
                ],
                endpoint="macro_f1_14",
                unit="source",
                status="blocked_until_rights_and_independent_gold_approved",
                eligible_rows=eligible,
            )
        ],
    )
    result = dict(
        manifest=manifest,
        counts=totals,
        issues=dict(db.execute("select issue,count(*) from flags group by issue")),
        agreement=pairs,
        groups=groups,
    )
    write(out / "summary.json", [result])
    return result


def demo(folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=False)
    files = []

    def add(role, rows):
        path = folder / (role + ".jsonl")
        write(path, rows)
        files.append(
            dict(role=role, path=str(path), run_id="fixture-1", revision="sim-1")
        )

    add("ledger", [dict(chunk_id=k) for k in ["a", "b", "missing", "a"]])
    add(
        "clean",
        [
            dict(
                chunk_id=k,
                text="Sample " + k,
                source_id="doc1" if k != "c" else "doc2",
                language="en" if k != "b" else "fr",
            )
            for k in "abc"
        ],
    )
    add("gold", [dict(chunk_id="a", label="none")])
    for lane in ["gemini", "mistral"]:
        rows = [
            dict(
                chunk_id=k,
                label="none"
                if k == "a" or k == "b" and lane == "gemini"
                else "loaded_language",
                confidence=0.4 if k == "b" else 0.95,
                annotator_model=lane + "-fixture",
                split="test" if k == "a" else "train",
            )
            for k in "abc"
        ]
        if lane == "gemini":
            rows.append(dict(chunk_id="bad", label="unknown", confidence=2))
        add(lane, rows)
    add("responses", [dict(raw="[]", expected=2)])
    add("failures", [dict(chunk_id="missing")])
    return files


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("python qa.py demo|manifest.json PRIVATE_FOLDER")
    out = Path(sys.argv[2])
    files = (
        demo(out / "fixtures")
        if sys.argv[1] == "demo"
        else json.loads(Path(sys.argv[1]).read_text())
    )
    print(audit(files, out / "qa")["counts"])
