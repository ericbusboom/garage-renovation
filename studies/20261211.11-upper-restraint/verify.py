"""Verify the retained release without rerunning PyNite or OpenSCAD."""
import csv
import json
from collections import Counter
from html.parser import HTMLParser
from math import isclose
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "viz" / HERE.name
BASE = OUT.parent / "20261211.10-east-transfer"


def read(path):
    with path.open(newline="") as source:
        return list(csv.DictReader(source))


def close(x, y):
    assert isclose(float(x), float(y), rel_tol=1e-7, abs_tol=1e-7), (x, y)


def check_link(href):
    if href.startswith("https://"):
        return
    path = OUT / href.split("#")[0]
    if path.is_dir():
        path = path / "index.html"
    assert path.is_file(), href


class Links(HTMLParser):
    def handle_starttag(self, tag, attrs):
        if tag == "a":
            check_link(dict(attrs)["href"])


manifest = json.loads((OUT / "manifest.json").read_text())
for key in ("study", "generator", "entrypoint", "viewer", "baseline"):
    check_link(manifest[key])
raw = (OUT / "results.json").read_text().strip()
data = json.loads(raw)
page = (OUT / manifest["entrypoint"]).read_text()
assert page == (HERE / "page.html").read_text().replace("/*RESULTS*/", raw)
Links().feed(page)
script = page.split("<script>")[1].split("</script>")[0]
subprocess.run(["node", "--check"], input=script, text=True, check=True)

counts = dict(runs=15, strength=885, angles=16320, girder=15300,
              connections=1360, rafters=4080, restraint=56, elastic=105,
              spring=30, members=1910, supports=8160)
assert counts == data["rows"]
assert set(manifest["data"]) == {"results.json", *(name + ".csv" for name in counts)}
tables = {k: read(OUT / (k + ".csv")) for k in counts}
for key, n in counts.items():
    assert len(tables[key]) == n, key
for key, source in zip(("runs", "restraint", "elastic", "spring"),
                       ("runs", "restraint", "lateral", "tests")):
    assert len(tables[key]) == len(data[source])
    for row, obj in zip(tables[key], data[source]):
        assert row.keys() == obj.keys()
        for k, v in obj.items():
            if v is None or isinstance(v, str):
                assert row[k] == (v or "")
            else:
                close(row[k], v)

original = {r["run"]: r for r in read(BASE / "checks.csv") if r["option"] == "match19"}
primary = [k for k in original if k.endswith("review")]
assert len(original) == 5 and len(primary) == 4
for model, expected in zip(("axis", "seat", "roll"), (1.540, 2.436, .312)):
    runs = [r for r in data["runs"] if r["model"] == model]
    assert {r["run"] for r in runs} == original.keys()
    assert [p["run"] for p in data["plots"][model]] == [r["run"] for r in runs if r["run"] in primary]
    assert round(max(r["service_deg"] for r in runs if r["run"] in primary), 3) == expected
    for r in runs:
        tag = r["run"]
        assert max(r["residual"], r["condensed"]) < .001
        if model == "axis":
            close(r["raw"], original[tag]["BE.upper_ratio"])
            close(r["rw"], original[tag]["R-W1_ratio"])

        def select(name):
            return [v for v in tables[name] if v["model"] == model and v["run"] == tag]

        strength, rotations = select("strength"), select("angles")
        assert len({v["combo"] for v in strength}) == 59
        assert Counter(Counter(v["combo"] for v in rotations).values()) == {16: 68}
        for field in ("raw", "adjusted", "cler_only", "both", "uniform_table"):
            close(max(float(v[field]) for v in strength), r[field])
        for prefix, field in (("S", "service_deg"), ("C", "strength_deg")):
            close(max(abs(float(v["roll_deg"])) for v in rotations
                      if v["combo"].startswith(prefix)), r[field])
        for v in strength:
            m = float(v["peak_moment_lbin"])
            quarters = sum(w * float(v["quarter" + str(i)]) for i, w in enumerate((3, 4, 3), 1))
            close(v["cb"], 12.5 * m / (2.5 * m + quarters))
        if model != "axis":
            schedule = {v["member"]: v for v in select("members")}
            assert len(schedule) == 191 and schedule["BE"]["section"] == "W14X22"
            for mark in ("B-2", "BE.upper", "R-W1"):
                assert schedule[mark]["section"] == "W12X19"
            for mark in ("R-W1", "BE.upper"):
                assert "KL/r" in schedule[mark]["flags"]
            assert len({v["base"] for v in select("supports")}) == 12
            feet = select("connections")
            assert all(float(v["My"]) == 0 for v in feet)
            if model == "seat":
                assert all(float(v["Mz"]) == 0 for v in feet)
            elif tag in primary:
                assert all(float(v["Fx"]) < 0 for v in feet
                           if v["post"] == "E.W3" and v["combo"].startswith("C"))

seats = [r for r in tables["strength"] if r["run"] in primary and r["model"] == "seat"]
M = max(float(r["peak_moment_lbin"]) for r in seats)
P = max(float(r["compression_lb"]) for r in seats)
assert max(float(r["reverse_lbin"]) for r in seats) < 1
for tag in primary:
    paths = [r for r in data["restraint"] if r["run"] == tag]
    assert len({v["mark"] for v in paths}) == 14
    assert [v["mark"] for v in paths if v["fraction"] >= 1] == ["E.clerestory"]
    for v in paths:
        close(v["screen_lb"], .02*M/11.85 + .01*P)
        close(v["target"], (10*M/11.85 + 8*P)/(.75*min(v["station"], 265.5-v["station"])))
        if v["free_rotation_post"] is not None:
            assert abs(v["free_rotation_post"]/v["stiffness"] - 1) < .01
    springs = {v["key"]: v for v in data["tests"] if v["run"] == tag}
    assert springs["mid"]["service_deg"] < springs["cler"]["service_deg"] < springs["w3"]["service_deg"]
    tied, = [v for v in data["lateral"] if v["model"] == "seat"
             and v["run"] == tag and v["condition"] == "tied"]
    for field in ("service_deg", "warp_service_deg"):
        close(tied[field], springs["free"][field])
assert all(r["mesh_difference"] < .003 and r["elastic_multiplier"] > 0 for r in data["lateral"])
close(*data["benchmark"])
print("Verified 15 runs, 885 strength checks, 56 lateral paths, 30 spring trials, "
      "105 elastic comparisons, prior ratios, links and viewer data.")
