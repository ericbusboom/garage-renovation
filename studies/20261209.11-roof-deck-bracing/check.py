"""Probe the accepted garage with level end rafters and alternate deck stiffness."""
import argparse
from itertools import product
from math import sqrt
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'src/garage-openscad'),
                str(ROOT / 'studies/20261209.08-w-beam-roof-fascia')]

import numpy as np
from Pynite import Analysis
from scipy.sparse.linalg import LinearOperator, eigsh, splu

import accepted_layout
import roof_fascia


def inspect_buckling(model, factors):
    case = min(factors, key=factors.get)
    free, _, _ = Analysis._partition_D(model)

    def free_dofs(matrix):
        return matrix.tocsc()[free, :][:, free].tocsc()

    elastic = free_dofs(model.Ke(case, check_stability=False))
    geometric = free_dofs(model.Kg(case, first_step=False))
    inverse = LinearOperator(elastic.shape, matvec=splu(elastic).solve)
    start = np.random.default_rng(22).normal(size=elastic.shape[0])
    _, modes = eigsh(-geometric, k=1, M=elastic, Minv=inverse, which='LA', v0=start, tol=1e-6)
    motion = np.zeros(6 * len(model.nodes))
    motion[free] = modes[:, 0]
    translation = motion.reshape(-1, 6)[:, :3]
    dominant_nodes = sorted(model.nodes.values(),
                            key=lambda node: -np.linalg.norm(translation[node.ID]))[:4]
    for node in dominant_nodes:
        members = [member.name for member in model.members.values()
                   if node in (member.i_node, member.j_node)]
        vector = translation[node.ID] / np.max(np.abs(translation))
        print('Mode node', node.name, vector.round(3), members, flush=True)


def inspect_deck_shear(model, combos):
    # Quads' local x is along their first edge (parallel to the eave).
    # Sample membrane shear at the integration points, in lb per foot.
    gauss = 1 / sqrt(3)
    peak = max((abs(quad.membrane(xi, eta, combo_name=case).ravel()[2]) * quad.t * 12,
                quad.name, case)
               for case, quad, xi, eta in product(combos, model.quads.values(),
                                                   (-gauss, gauss), (-gauss, gauss)))
    shear, quad, case = peak
    print(f'Peak sampled deck shear {shear:.1f} plf ({quad}, {case})', flush=True)


def continuous_kingposts(cap, model):
    """Keep each tube continuous through its internal level-rafter joint."""
    for name in ('Cross W web 02', 'Cross E web 02'):
        parent = cap.bars[name]
        for index, (bar, _) in enumerate(cap.segment_groups[name]):
            end_i = bar.start == parent.start
            end_j = bar.end == parent.end
            model.def_releases(f'{name}#{index}', Ryi=end_i, Rzi=end_i,
                               Rxj=end_j, Ryj=end_j, Rzj=end_j)


class StudyComplete(Exception):
    """Exit the accepted build after the study's solves, before any exports."""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stiffness', nargs='*', type=float, default=[8, 20, 60, 123.8, 154.1],
                        help='effective shear stiffnesses in kip/in')
    parser.add_argument('--mesh', type=float, help='maximum cap member element length in inches')
    parser.add_argument('--continuous-kingposts', action='store_true',
                        help='keep the two cross-truss kingposts continuous through the rafter connections')
    args = parser.parse_args()
    solve = roof_fascia.solve
    stability_factors = roof_fascia.stability_factors

    def inspect(model):
        factors = stability_factors(model)
        inspect_buckling(model, factors)
        inspect_deck_shear(model, factors)
        return factors

    def run_study(cap, *, second_order, deck_shear, mesh, load_builder):
        mesh = args.mesh if args.mesh is not None else mesh
        print('Roof work points (XYZ inches)', cap.outline, flush=True)

        def build_loads(*positional, **keywords):
            builder = load_builder(*positional, **keywords)
            if args.continuous_kingposts:
                continuous_kingposts(cap, builder.model)
            return builder

        for stiffness in args.stiffness:
            print(f'Deck stiffness {stiffness:g} kip/in, member mesh {mesh:g} in', flush=True)
            result = solve(cap, second_order=False, deck_shear=1000 * stiffness,
                           mesh=mesh, load_builder=build_loads)
            factors = result['elastic_buckling_factors']
            case = min(factors, key=factors.get)
            print(f'Buckling factor {factors[case]:.6f} ({case})', flush=True)
            gravity = 'C3 1.2D+1.6Lr+1.0L'
            if gravity != case:
                print(f'Roof-live gravity buckling factor {factors[gravity]:.6f}', flush=True)
            print(f'Cap vertical service displacement {result["cap_service_vertical_in"]:.3f} in',
                  flush=True)
        raise StudyComplete

    with TemporaryDirectory() as tmp, patch.object(roof_fascia, 'solve', run_study), \
         patch.object(roof_fascia, 'stability_factors', inspect):
        try:
            accepted_layout.build_accepted_layout(roof_fascia.OPENSCAD, Path(tmp),
                                                  level_end_rafters=True)
        except StudyComplete:
            return


if __name__ == '__main__':
    main()
