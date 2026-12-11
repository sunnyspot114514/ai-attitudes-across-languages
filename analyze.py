"""Aggregate public interviews without exporting text, IDs, or individual rows."""
from collections import Counter, defaultdict
from pathlib import Path
import argparse, csv, json, hashlib, time, zipfile
try:
    import orjson
    loads = orjson.loads
except ImportError:
    loads = json.loads

ROOT = Path(__file__).resolve().parent
Q = "What they'd want Anthropic to do"
L = "What they want from Anthropic"
SAFE = "Develop AI more safely"
FAST = "Speed up development and remove restrictions"
TOPICS = {
    "safety": (SAFE,), "slow": (SAFE, "Slow down for safety"),
    "speed": (FAST, "Speed up development"),
    "access": ("Improve access to it",),
    "society": ("Help people and society",),
    "quality": ("Improve Claude's responses",),
    "censorship": (FAST, "Reduce censorship"),
    "welfare": (SAFE, "Care for AI welfare"),
}
LANGS = dict(en="English", es="Spanish", pt="Portuguese", ja="Japanese",
             fr="French", de="German", ko="Korean", it="Italian", ru="Russian",
             zh="Chinese", id="Indonesian", ar="Arabic")
MIN_LANG = 1000
MIN_CELL = 30
EXCLUDE_GEO = {"", "XD", "XE", "XG", "XI", "XZ"}

def write_csv(path, rows):
    rows = list(rows)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

def pct(k, n):
    return 100 * k / n if n else None

def main():
    p = argparse.ArgumentParser()
    p.add_argument("archive", type=Path)
    p.add_argument("--out", type=Path, default=ROOT/"results")
    args = p.parse_args()
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    counts, answered = Counter(), Counter()
    tag, main_tag = defaultdict(Counter), defaultdict(Counter)
    totals = Counter()
    seen = set()
    start = time.monotonic()
    with zipfile.ZipFile(args.archive) as z, z.open("transcripts.jsonl") as f:
        for i, line in enumerate(f, 1):
            r = loads(line)
            if r["id"] in seen:
                raise ValueError("Duplicate interview ID")
            seen.add(r["id"])
            cell = (r["country"], r["language"])
            counts[cell] += 1
            topics, primary = set(), set()
            for t in r["tags"]:
                k = (t["question"], t["list"], tuple(t["path"]))
                topics.add(k)
                if t["rank"] == "main":
                    primary.add(k)
            tag[cell].update(topics)
            main_tag[cell].update(primary)
            totals.update(topics)
            if any(q == Q and l == L for q, l, _ in topics):
                answered[cell] += 1
            if i % 50000 == 0:
                print(f"{i:,} interviews / {time.monotonic()-start:.1f}s", flush=True)
    langs = Counter()
    for (c, l), n in counts.items():
        langs[l] += n
    keys = sorted(totals)
    countries = sorted({c for c, l in counts if c not in EXCLUDE_GEO})
    major = [l for l,n in langs.most_common() if n >= MIN_LANG]
    def total(l, key, source=tag, cs=None):
        return sum(source[c, ll][key] for c, ll in counts
                   if ll == l and (cs is None or c in cs))
    def denominator(l, source=counts, cs=None):
        return sum(source[c,ll] for c,ll in counts
                   if ll == l and (cs is None or c in cs))
    def overlap(l, threshold=MIN_CELL):
        return [c for c in countries if counts[c,l]>=threshold and counts[c,"en"]>=threshold]
    def matched(l, key, cs, source=tag, denom=counts):
        # Weight both groups by the focal language's distribution in the overlap.
        cs = [c for c in cs if denom[c,l] and denom[c,"en"]]
        n = sum(denom[c,l] for c in cs)
        if not n:
            return None, None
        a = sum(source[c,l][key] for c in cs)/n*100
        b = sum(denom[c,l]/n * source[c,"en"][key]/denom[c,"en"] for c in cs)*100
        return a,b

    write_csv(out/"language_counts.csv", (dict(language=l, interviews=n,
              q8_tagged=denominator(l,answered)) for l,n in langs.most_common()))
    # All tag paths, including hierarchy nodes. Small groups and positive counts
    # <5 are omitted to limit disclosure; zero counts are not suppressed.
    def tag_rows():
        for l,n in langs.most_common():
            if n < 30:
                continue
            lc = Counter(); mc = Counter()
            for c,ll in counts:
                if ll == l:
                    lc.update(tag[c,ll]); mc.update(main_tag[c,ll])
            for q,ls,path in keys:
                k = (q,ls,path)
                a,b = lc[k],mc[k]
                yield dict(language=l, n=n, question=q, tag_list=ls,
                           tag_path=" > ".join(path),
                           count=a if a==0 or a>=5 else "",
                           rate_pct=pct(a,n) if a==0 or a>=5 else "",
                           main_count=b if b==0 or b>=5 else "",
                           main_rate_pct=pct(b,n) if b==0 or b>=5 else "")
    write_csv(out/"all_tag_rates.csv",tag_rows())

    rows, robustness = [], []
    for l in major:
        cs = overlap(l) if l!="en" else []
        for topic,path in TOPICS.items():
            key = Q,L,path
            n = langs[l]
            mn = denominator(l, cs=cs)
            a,b = matched(l,key,cs)
            rows.append(dict(language=l, name=LANGS.get(l,l), n=n, topic=topic,
                count=total(l,key), raw_pct=pct(total(l,key),n),
                main_pct=pct(total(l,key,main_tag),n),
                tagged_only_pct=pct(total(l,key),denominator(l,answered)),
                overlap_n=mn, overlap_en_n=denominator("en",cs=cs),
                overlap_geographies=len(cs), coverage_pct=pct(mn,n),
                overlap_pct=a, matched_en_pct=b,
                delta_pp=None if a is None else a-b))
            if l!="en":
                for threshold in [20,30,50,100]:
                    cc=overlap(l,threshold)
                    for variant, src, den in [("any_tag",tag,counts),
                            ("main_tag",main_tag,counts),("tagged_only",tag,answered)]:
                        aa,bb=matched(l,key,cc,src,den)
                        robustness.append(dict(language=l,topic=topic,threshold=threshold,
                            variant=variant,geographies=len(cc),
                            overlap_n=denominator(l,cs=cc),
                            focal_pct=aa,english_pct=bb,
                            delta_pp=None if aa is None else aa-bb))
    write_csv(out/"language_topics.csv",rows)
    write_csv(out/"robustness.csv",robustness)
    us=[]
    for l in ("zh","en"):
        for topic,path in TOPICS.items():
            n=counts["US",l]
            k=tag["US",l][(Q,L,path)]
            us.append(dict(language=l,topic=topic,n=n,count=k,rate_pct=pct(k,n)))
    write_csv(out/"us_chinese_english.csv",us)
    sha=hashlib.sha256()
    with args.archive.open("rb") as f:
        for block in iter(lambda:f.read(1024*1024), b""):
            sha.update(block)
    meta=dict(interviews=len(seen),unique_ids=len(seen),languages=len(langs),
              tag_paths=len(keys),major_languages=len(major),
              major_interviews=sum(langs[l] for l in major),
              archive_sha256=sha.hexdigest(),
              major_language_threshold=MIN_LANG,common_support_threshold=MIN_CELL,
              excluded_geo_codes=sorted(EXCLUDE_GEO),
              chinese_overlap_codes=overlap("zh"))
    (out/"summary.json").write_text(json.dumps(meta,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(meta,indent=2),flush=True)
    for row in rows:
        if row["topic"] in ("safety","slow","speed"):
            print(row["language"],row["topic"],
                  round(row["raw_pct"],2),
                  round(row["delta_pp"],2) if row["delta_pp"] is not None else "-")
if __name__ == "__main__":
    main()
