"""Compile the portable review sheet from the CSV ledger and accepted geometry."""
import csv
import json
from meshes import G, HERE, ROOT, solid

OUT = ROOT / "viz" / HERE.name

def records(stem):
    with (HERE / (stem+".csv")).open() as source:
        return list(csv.DictReader(source))


def compile_sheet():
    stations = {r["station"]:r for r in records("stations")}
    for s in stations.values():
        s.update(actions=[],bases=[],contacts=[],duplicates=[])
    for r in records("end-actions"):
        if r["station"] != "mesh" and r["point"] != "link":
            stations[r["station"]]["actions"].append([r[k] for k in (
                "element","side","point","bend","twist","N_lb","V_lb","T_lb_in","M_lb_in","M_lb_in_case")])
    for r in records("bases"):
        stations[r["station"]]["bases"].append(r)
    for r in records("parallel-paths"):
        stations[r["station"]]["duplicates"].append(r["member"])
    for r in records("contacts"):
        if r["stations"]:
            for k in r["stations"].split(" | "):
                stations[k]["contacts"].append([r[f] for f in ("a","b","overlap_in3","gap_in")])
    for s in stations.values():
        assert s["actions"]
    checks = {r["test"]:r for r in records("sensitivity")}
    comparison = (HERE / "crossings.html").read_text()
    for run in ("baseline","split_BWI","through_BWI"):
        assert f'{float(checks[run]["peak_ratio"]):.3f}' in comparison
    deck = solid("Loft floor")
    assert all(abs(deck.min_gap(solid(k),10)-2.375)<.001 for k,m in G["members"].items() if m["family"]=="wood")
    data = dict(stations=stations,frame={k:[v["start"],v["end"]] for k,v in G["members"].items()})
    sheet = (HERE / "sheet.template.html").read_text().replace("<!--CROSSINGS-->",comparison)
    sheet = sheet.replace("/*LEDGER*/",json.dumps(data,separators=(",",":")))
    OUT.mkdir(exist_ok=True)
    (OUT / "index.html").write_text(sheet)


if __name__ == "__main__":
    compile_sheet()
