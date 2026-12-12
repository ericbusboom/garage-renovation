"""Recreate the selected frame and capture its actual end actions, without writing to viz."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import argparse
import json
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / p) for p in (
    "src/garage-openscad", "studies/20261209.11-roof-deck-bracing",
    "studies/20261209.08-w-beam-roof-fascia")]
import accepted_crane
import roof_fascia
import frame
import loads

BASE = ROOT / "viz" / accepted_crane.RELEASE
TRIALS = ("baseline", "reference_linear", "brace_pins", "floor_wind_off", "runway_pins", "through_BWI", "split_BWI", "storage_mass")
RUNWAYS = {"Cross W girder", "Cross E girder"}


def change_for_test(b, trial):
    """Each diagnostic changes just one assumption in memory."""
    if trial == "floor_wind_off":
        original = b.wind

        def wind(*args):
            with patch.object(b, "surfaces", {k: s for k, s in b.surfaces.items() if s.kind != "floor"}):
                original(*args)
        b.wind = wind
    elif trial == "storage_mass":
        # A uniform illustrative share, applied where L100 actually lands.
        original = b.nodal_weights

        def with_storage():
            weights = original()
            added = 0.
            for el in b.model.members.values():
                for direction, w1, w2, _, _, case, *_ in el.DistLoads:
                    if direction == "FY" and case == "L100":
                        for n in (el.i_node.name, el.j_node.name):
                            mass = -.25 * (w1 + w2) * el.L() / 4
                            weights[n] = weights.get(n, 0.) + mass
                            added += mass
            assert abs(added + .25*b.applied["L100"].fy) < .1
            return weights
        b.nodal_weights = with_storage
    elif trial == "brace_pins":
        for name in ("CT.diag.E","CT.diag.W","W.rear.brace"):
            a, z = b.index[name][0], b.index[name][-1]
            if a == z:
                b.model.def_releases(a, Ryi=True, Rzi=True, Ryj=True, Rzj=True, Rxj=True)
            else:
                b.model.def_releases(a, Ryi=True, Rzi=True)
                b.model.def_releases(z, Ryj=True, Rzj=True, Rxj=True)
    elif trial == "runway_pins":
        for name in sorted(RUNWAYS):
            a, z = b.index[name][0], b.index[name][-1]
            b.model.def_releases(a, Ryi=True, Rzi=True)
            b.model.def_releases(z, Ryj=True, Rzj=True)
    elif trial in ("through_BWI", "split_BWI"):
        names = ("B-1A", "B-2") if trial == "through_BWI" else ("BWI",)
        changes = 0
        for name in names:
            for key in b.index[name]:
                m = b.model.members[key]
                flags = {}
                for end, n in (("i", m.i_node), ("j", m.j_node)):
                    if n.X == 3.75 and -n.Z in (128, 185):
                        flags.update({"Ry"+end: True, "Rz"+end: True})
                        changes += 1
                if flags:
                    b.model.def_releases(key, **flags)
        assert changes == 4


def snapshot(b, path):
    model = b.model
    cases = list(loads.strength_combos(loads.DESIGN_LIVE_CASE))
    # Member3D.f is a local end-action vector. PhysMember may contain several
    # sub-members. Only use the two outside faces of the analytical segment.
    actions, records = [], []
    for key, el in sorted(model.members.items()):
        parts = list(el.sub_members.values())
        assert parts[0].i_node is el.i_node and parts[-1].j_node is el.j_node
        for side, node, part, start in (("i", el.i_node, parts[0], 0),
                                        ("j", el.j_node, parts[-1], 6)):
            released = list(map(bool, el.Releases[start:start+6]))
            assert released == list(map(bool, part.Releases[start:start+6]))
            records.append(dict(element=key, side=side, node=node.name,
                                member=None if el.material.name == "link" else key.rsplit("#", 1)[0],
                                released=released))
            actions.append([part.f(case)[start:start+6, 0] for case in cases])
    nodes = {k: frame.to_model((p.X, p.Y, p.Z)) for k, p in model.nodes.items()}
    bases = {k: [[p.RxnFX[c], -p.RxnFZ[c], p.RxnFY[c]] for c in cases]
             for k, p in model.nodes.items() if p.support_DY}
    assert all(all(getattr(model.nodes[n], "support_"+a) for a in ("DX","DY","DZ"))
               and not any(getattr(model.nodes[n], "support_"+a) for a in ("RX","RY","RZ"))
               for n in bases)
    data = dict(cases=cases, ends=records, nodes=nodes, bases=bases,
                quads={k: [getattr(q, a+"_node").name for a in "ijmn"] for k,q in model.quads.items()})
    array = np.array(actions)
    assert np.isfinite(array).all()
    np.savez_compressed(path, info=json.dumps(data), actions=array)


def rerun(out, openscad, state, trial, soft=False):
    solve = roof_fascia.solve
    variant = "soft-second" if soft else "second"
    label = f"{state}-{'5' if soft else '20'}-{trial}"
    filename = ("" if state == "deployed" else "stowed-") + accepted_crane.ANALYSES[variant][3]
    saved = json.loads((BASE/filename).read_text())

    def instrument(cap, *, load_builder, **kw):
        def factory(*args, **kwargs):
            b = load_builder(*args, **kwargs)
            change_for_test(b, trial)
            factory.builder = b
            return b
        if trial == "reference_linear":
            kw["second_order"] = False  # keep 12 in mesh and brace refinement
        result = solve(cap, load_builder=factory, **kw)
        if trial == "baseline":
            err = max(abs(v["dcr"]-saved["members"][m]["dcr"]) for m,v in result["members"].items())
            print(label, "max absolute member ratio difference", err, flush=True)
            assert err < .0001
            snapshot(factory.builder, out/(label+".npz"))
        else:
            # Keep the diagnostic even if it fails the accepted absolute
            # force-tolerance test. Preserve the same threshold in the ledger.
            residual = max(abs(v) for row in result["force_balance_residual_lb_pynite_xyz"].values() for v in row)
            print(label, "max residual lb", residual, flush=True)
            if residual >= .2:
                # Pair with a linear diagnostic on the same mesh. Do not use
                # this second-order solution as a verified comparison.
                (out/(label+".json")).write_text(json.dumps(result, allow_nan=False))
                linear = solve(cap, load_builder=factory, **{**kw, "second_order":False})
                (out/(label+"-linear.json")).write_text(json.dumps(linear, allow_nan=False))
                raise ResidualFlag
        return result

    class ResidualFlag(Exception):
        pass

    with TemporaryDirectory() as tmp, patch.object(roof_fascia, "solve", instrument):
        try:
            accepted_crane.run_state(Path(tmp), openscad, state, [variant])
        except ResidualFlag:
            print("Flagged second-order result. See linear cross-check.", flush=True)
            return
        (out/(label+".json")).write_bytes((Path(tmp)/filename).read_bytes())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("--openscad", default="/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD")
    parser.add_argument("--only", nargs="+", choices=TRIALS, default=TRIALS)
    args = parser.parse_args()
    args.work.mkdir(parents=True, exist_ok=True)
    for trial in args.only:
        configs = [(s, d) for d in (False, True) for s in ("deployed", "stowed")]
        for state, soft in (configs if trial == "baseline" else configs[:1]):
            print(trial, state, "5" if soft else "20", flush=True)
            rerun(args.work, args.openscad, state, trial, soft)
