"""Reconcile physical stations, visible member pairs and PyNite end releases."""
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import argparse
import csv
import json
import math

import numpy as np

from meshes import G, HERE, MESHES, ROOT, pairs, solid

BASE = ROOT / "viz/20261210.04-accepted-sliding-tube-crane"
LABELS = [s+"-"+k for k in ("20","5") for s in ("deployed","stowed")]
TOL = .01  # square-cut and solid-envelope study thresholds, inches or cubic inches


def write(name, rows):
    with (HERE/name).open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def read(work):
    actions, bases, reference = [], [], None
    for label in LABELS:
        with np.load(work/(label+"-baseline.npz")) as f:
            info = json.loads(str(f["info"]))
            actions.append(f["actions"])
        bases.append(info.pop("bases"))
        if reference is None:
            reference = info
        assert reference == info
    # 4 sets x 27 factored cases. Preserve a signed concurrent vector at
    # peak uplift and horizontal reaction instead of combining separate peaks.
    cases = [k+" "+c for k in LABELS for c in reference["cases"]]
    reactions = {n: np.concatenate([v[n] for v in bases]) for n in bases[0]}
    return reference, cases, np.concatenate(actions,axis=1), reactions


def group(info, reactions):
    xyz, ends = info["nodes"], info["ends"]
    points = {e["node"] for e in ends}
    groups = {n: {n} for n in points}
    links = {}
    for i, j, note in G["links"]:
        both = groups[i] | groups[j]
        for n in both:
            groups[n] = both
        links[tuple(sorted((i,j)))] = note
    assert set(links) == {tuple(sorted([a["node"], b["node"]]))
                          for a,b in zip(ends[::2],ends[1::2]) if not a["member"]}
    for n,v in G["nodes"].items():
        if n in points:
            assert np.allclose(xyz[n], [v[k] for k in "xyz"], atol=1e-6, rtol=0)
    at = defaultdict(list)
    for i,e in enumerate(ends):
        at[e["node"]].append(i)
    stations, identifiers, shared = [], {}, defaultdict(list)
    for group in sorted(set(tuple(sorted(s)) for s in groups.values()),
                        key=lambda s: (min(tuple(xyz[n][i] for i in [2,1,0]) for n in s),s)):
        indices = [i for n in group for i in at[n]]
        count = Counter(ends[i]["member"] for i in indices if ends[i]["member"])
        panels = sorted(k for k,v in info["quads"].items() if set(group).intersection(v))
        base = set(reactions).intersection(group)
        guide = any(" crane " in n for n in group)
        if len(count)==1 and sum(count.values())==2 and len(group)==1 and not (panels or base or guide):
            continue  # interior mesh station on a single member
        sid = f'J{len(stations)+1:03d}'
        identifiers.update(dict.fromkeys(group, sid))
        for pair in combinations(sorted(count),2):
            shared[pair].append(sid)
        loc = min((xyz[n] for n in group),key=lambda p: (p[2],p[1],p[0]))
        labels = []
        if base:
            labels.append("pinned base")
        if guide:
            labels.append("guide load")
        if panels:
            labels.append("deck")
        if any("joist" in m for m in count):
            labels.append("joist seat")
        if any(m.startswith("BR-") or m in ("W.rear.brace","CT.diag.E","CT.diag.W") for m in count):
            labels.append("brace")
        if any(m.startswith(("LT.", "RS @")) for m in count):
            labels.append("rafter")
        if any(m in G["transverse_girders"] for m in count):
            labels.append("runway")
        if sum(G["members"][m]["family"]=="W" for m in count)>=2:
            labels.append("beam crossing")
        if any(n.startswith("Cap node") for n in group):
            labels.append("roof")
        pins = sorted({ends[i]["member"] for i in indices if ends[i]["released"][4]})
        stations.append(dict(station=sid, x_in=round(loc[0],4), y_in=round(loc[1],4), z_low_in=round(loc[2],4),
                             family=" / ".join(labels) or "frame", members=" | ".join(sorted(count)),
                             bending_releases=" | ".join(pins), deck_cells=" | ".join(panels),
                             offsets=" | ".join(note for (i,j),note in links.items() if i in group),
                             nodes=" | ".join(group)))
    return stations, identifiers, shared


def audit_geometry(info, identifiers):
    xyz = info["nodes"]
    lines = defaultdict(list)
    for m,i,j in G["segments"]:
        lines[m].append((i,j))
    assert set(lines) == set(G["members"]) == set(G["sections"])
    rows = []
    for m,pieces in sorted(lines.items()):
        start,end = [np.asarray(G["members"][m][k]) for k in ("start","end")]
        unit = (end-start)/np.linalg.norm(end-start)
        nodes = Counter(n for p in pieces for n in p)
        tips = [n for n in nodes if nodes[n]==1]
        assert len(tips)==2
        deviation = max(np.linalg.norm(np.cross(xyz[n]-start,unit)) for n in nodes)
        path = sum(math.dist(xyz[i],xyz[j]) for i,j in pieces)
        extra = path-math.dist(*(xyz[n] for n in tips))
        if deviation > TOL or extra > TOL:
            rows.append(dict(member=m, deviation_in=round(deviation,4), excess_path_in=round(extra,4)))
    print("Axis flags",rows)
    write("axis-flags.csv",rows)
    spans = []
    for i,j,note in G["links"]:
        p,q = [np.asarray(xyz[k]) for k in (i,j)]
        unit = (q-p)/np.linalg.norm(q-p)
        for m,segments in lines.items():
            for x,y in segments:
                if any(np.linalg.norm(np.cross(xyz[n]-p,unit)) > .001 for n in (x,y)):
                    continue
                lo,hi = sorted(np.dot(xyz[n]-p,unit) for n in (x,y))
                length = min(np.linalg.norm(q-p),hi)-max(0,lo)
                if length > TOL:
                    spans.append(dict(station=identifiers[i],link_start=i,link_end=j,member=m,
                                      start=x,end=y,overlap_in=round(length,4),reason=note))
    print("Collinear offsets",len({(v["link_start"],v["link_end"]) for v in spans}))
    write("parallel-paths.csv",spans)


def audit(work):
    info,cases,actions,bases = read(work)
    stations,ids,shared = group(info,bases)
    ends = info["ends"]
    nodes = info["nodes"]
    assert len(cases)==108 and len(bases)==11
    print("Stations",len(stations),"members",len(G["members"]),"links",len(G["links"]))
    write("stations.csv",stations)
    audit_geometry(info,ids)
    contacts = list(pairs(shared))
    print("Pairs",len(contacts),"overlaps",sum(p["overlap_in3"]>TOL for p in contacts),
          "outside joint groups",sum(not p["stations"] for p in contacts))
    write("contacts.csv",contacts)
    print("Joist gaps, in",Counter(round(solid("Loft floor").min_gap(solid(k),100),3)
                                   for k,m in G["members"].items() if m["family"]=="wood"))
    counts = Counter((e["member"],e["node"]) for e in ends if e["member"])
    assert set(m for m,n in counts)==set(G["members"])
    for m in G["members"]:
        assert sum(v==1 for (name,_),v in counts.items() if name==m)==2
    rows = []
    for i,e in enumerate(ends):
        m,n = e["member"],e["node"]
        rel = e["released"]
        assert not any(rel[:3]) and rel[4]==rel[5]
        if rel[4]:
            assert abs(actions[i,:,4:]).max() < .1
        pos = "link" if not m else "tip" if counts[m,n]==1 else "interior"
        if pos=="tip":
            assert n in ids
        row = dict(station=ids.get(n,"mesh"),node=n,element=e["element"],side=e["side"],
                   member=m or "offset",point=pos,section=G["sections"].get(m,""),
                   viewer=MESHES[m]["member"]["classification"] if m else "",
                   bend="released" if rel[4] else "retained",
                   twist="released" if rel[3] else "retained")
        row.update(zip(("x_in","y_in","z_in"),(round(x,4) for x in nodes[n])))
        for label,arr in (("N_lb",abs(actions[i,:,0])),("V_lb",np.linalg.norm(actions[i,:,1:3],axis=1)),
                          ("T_lb_in",abs(actions[i,:,3])),("M_lb_in",np.linalg.norm(actions[i,:,4:],axis=1))):
            peak = int(arr.argmax())
            row[label] = round(float(arr[peak]),1)
            row[label+"_case"] = cases[peak] if row[label] else ""
        rows.append(row)
    print("End flags", Counter((r["point"],r["bend"]) for r in rows))
    print("Tips",Counter((r["viewer"],r["bend"]) for r in rows if r["point"]=="tip"))
    write("end-actions.csv",rows)
    foundation = []
    for n,arr in bases.items():
        horizontal = np.linalg.norm(arr[:,:2],axis=1)
        for kind,idx in (("min Z",arr[:,2].argmin()),("max Z",arr[:,2].argmax()),("max H",horizontal.argmax())):
            foundation.append(dict(station=ids[n],support=n,event=kind,case=cases[idx],
                                   east_lb=round(arr[idx,0],1),north_lb=round(arr[idx,1],1),
                                   up_lb=round(arr[idx,2],1),horizontal_lb=round(horizontal[idx],1)))
    write("bases.csv",foundation)
    print("Largest uplift",min(foundation,key=lambda r:r["up_lb"]))
    print("Largest compression",max(foundation,key=lambda r:r["up_lb"]))
    print("Largest shear",max(foundation,key=lambda r:r["horizontal_lb"]))
    print("Archived force residual, lb",max(abs(v) for f in BASE.glob("*analysis*.json")
          for row in json.loads(f.read_text())["force_balance_residual_lb_pynite_xyz"].values() for v in row))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    audit(parser.parse_args().work)
