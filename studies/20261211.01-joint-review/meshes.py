"""Read the actual accepted viewer meshes, including its cuts and display offsets."""
from base64 import b64decode
from pathlib import Path
import json
import re

import manifold3d as mf
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RELEASE = ROOT / "viz/20261210.05-accepted-utility-layout"
G = json.loads((RELEASE/"geometry.json").read_text())
HTML = (RELEASE/"garage-3d.html").read_text()
Q = float(re.search(r"const MESH_Q=([.\d]+);", HTML).group(1))
MESHES = json.JSONDecoder().raw_decode(HTML.split("const MESHES=")[1])[0]
assert set(G["members"]) == {k for k, d in MESHES.items() if "member" in d}


def coordinates(name):
    data = MESHES[name]
    xyz = np.frombuffer(b64decode(data["p"]), "<i4").reshape(-1,3) * (Q/25.4)
    faces = np.frombuffer(b64decode(data["i"]), f'<u{data["w"]}').reshape(-1,3)
    return xyz, faces


def solid(name):
    xyz, faces = coordinates(name)
    body = mf.Manifold(mf.Mesh64(xyz, faces.astype(np.uint64)))
    assert body.status() == mf.Error.NoError and body.volume() > 0, name
    return body


def pairs(shared):
    bodies = {k: solid(k) for k in sorted(G["members"])}
    boxes = {k: s.bounding_box() for k,s in bodies.items()}
    for a,sa in bodies.items():
        for b,sb in bodies.items():
            if a >= b:
                continue
            joints = shared.get((a,b), [])
            if not joints and any(boxes[a][i+3] < boxes[b][i] or boxes[b][i+3] < boxes[a][i]
                                  for i in range(3)):
                continue
            cut = sa ^ sb
            assert cut.status() == mf.Error.NoError
            v = cut.volume()
            if v > .01 or joints:
                gap = sa.min_gap(sb, 1000) if v < 1e-8 else 0
                yield dict(a=a, b=b, stations=" | ".join(joints),
                           overlap_in3=round(v,4), gap_in=round(gap,4))


if __name__ == "__main__":
    print("Deck",solid("Loft floor").bounding_box())
    for n in ["loft bay 1 joist 1","BWI","B-1A","BE","Shed west beam","Cross W girder"]:
        print(n,solid(n).bounding_box())
    hits = list(pairs({}))
    print(len(hits))
    print(*sorted(hits,key=lambda d:-d["overlap_in3"])[:14],sep="\n")
