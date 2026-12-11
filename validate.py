"""Check integrity and the published aggregate/figure contract."""
import csv, json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def read(name):
    with (ROOT/"results"/name).open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))
m=json.loads((ROOT/"results/summary.json").read_text(encoding="utf-8"))
c=read("language_counts.csv"); r=read("language_topics.csv"); b=read("robustness.csv")
assert len(c)==m["languages"]==82
assert sum(int(x["interviews"]) for x in c)==m["interviews"]==m["unique_ids"]==187098
assert m["tag_paths"]==461
assert len(r)==m["major_languages"]*8==96
assert len(b)==11*8*4*3
idx={(x["language"],x["topic"]):x for x in r}
for x in r:
    assert 0<=int(x["count"])<=int(x["n"])
    assert abs(100*int(x["count"])/int(x["n"])-float(x["raw_pct"]))<1e-9
    if x["delta_pp"]:
        assert abs(float(x["overlap_pct"])-float(x["matched_en_pct"])-float(x["delta_pp"]))<1e-9
for topic,sign in [("safety",-1),("slow",-1),("speed",1)]:
    assert all(float(x["delta_pp"])*sign>0 for x in b if x["language"]=="zh" and x["topic"]==topic)
    assert int(idx["zh",topic]["overlap_n"])==2285
for stem in ["01_language_policy","02_chinese_english","03_geography_standardized","04_topic_differences"]:
    for ext in ["png","svg"]:
        assert (ROOT/"figures"/(stem+"."+ext)).stat().st_size>1000
assert not list(ROOT.glob("*.zip"))
print("PASS: verified totals, topic rates, standardized differences, sensitivity directions and all 8 figure exports.")
