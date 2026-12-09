"""Compare whole-garage hip-cap stability alternatives at the accepted wind basis."""
import argparse
from dataclasses import asdict
import json
import math
from pathlib import Path
import shutil
import sys

import numpy as np
from Pynite import Analysis
from scipy.sparse.linalg import LinearOperator, eigsh, splu

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'src' / 'garage-openscad'))
import coupled_roof as roof

OPENSCAD = shutil.which('openscad') or '/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD'
DECK_SHEAR = 20_000


def hss(width, depth, thickness, label):
    return label, roof.tube_profile(width, depth, thickness), ('HSS', width, depth, thickness)


BRACE = hss(1.5, 1.5, .125, 'HSS1½×1½×1/8 trial')
BOTTOM = hss(2, 2, .125, 'HSS2×2×1/8 trial')
RIDGE = hss(2, 3, .125, 'HSS3×2×1/8 trial')
SEAT = hss(2.5, 2.5, .125, 'HSS2½×2½×1/8 trial')
END_RAFTER = hss(2, 4, .125, 'HSS4×2×1/8 trial')
CHANNEL_REPLACEMENT = hss(2, 3, .083, 'HSS3×2×0.083 trial')
SHORT_CHANNEL_REPLACEMENT = hss(2, 2, .083, 'HSS2×2×0.083 trial')
END_SEAT = hss(3, 3, .125, 'HSS3×3×1/8 trial')


class TrialCap(roof.Cap):
    pinned_roles = roof.Cap.pinned_roles | {'chord_brace'}

    def __init__(self, openscad, *, bridge=False, tubes=False, seat_ridge=False, upper_restraint=False,
                 closed_sections=False, light_closed=False, row_fractions=None, center_end_rafters=False):
        super().__init__(openscad, row_fractions=row_fractions, center_end_rafters=center_end_rafters)
        self.tubes = tubes
        self.seat_ridge = seat_ridge
        self.closed_sections = closed_sections
        self.light_closed = light_closed
        self.brace_points = {}
        self.credit_braces = bridge
        if bridge:
            self.add_bridging()
        if upper_restraint:
            self.add_upper_restraint()

    def add_bridging(self):
        deck_nodes = sorted({p for cell in self.cells for p in cell})
        braces = []
        for name, chord in self.bars.items():
            if chord.role != 'bottom':
                continue
            joint = self.segment_groups[name][-1][0].start
            a, b = np.array(chord.start[:2]), np.array(chord.end[:2])
            direction = (b-a)/np.linalg.norm(b-a)
            lateral = np.array([-direction[1], direction[0]])
            # Restrain the inner hip panel point or transverse midpoint
            # with a diagonal to an off-plane diaphragm node.
            def lateral_fraction(p):
                return abs((np.array(p[:2])-joint[:2]) @ lateral)/math.dist(p, joint)

            target = min((p for p in deck_nodes if math.dist(joint, p) > 15
                          and p[2] > joint[2] + 5 and lateral_fraction(p) >= .65),
                         key=lambda p: math.dist(p, joint))
            braces.append(roof.Bar(f'{chord.group} bottom restraint', 'chord_brace', joint, target))
            self.brace_points[name] = [joint]
        self.set_bars([*self.bars.values(), *braces])

    def add_upper_restraint(self):
        deck_nodes = {p for cell in self.cells for p in cell}
        braces = []
        for name, chord in self.bars.items():
            if chord.role != 'top' or not chord.group.startswith('Hip'):
                continue
            joints = {segment.start for segment, _ in self.segment_groups[name]} - deck_nodes - {chord.start}
            direction = np.subtract(chord.end, chord.start)
            for joint in sorted(joints):
                def suitable(p):
                    # Keep the diagonal on one of the hip's two roof faces.
                    delta = np.subtract(p, joint)
                    if abs(delta[0]*direction[1] - delta[1]*direction[0]) < 0.5*np.linalg.norm(delta[:2])*np.linalg.norm(direction[:2]):
                        return False
                    return any(abs(delta[i]*direction[2]/direction[i] - delta[2]) < .03
                               for i in (0, 1))

                target = min((p for p in deck_nodes if suitable(p)), key=lambda p: (math.dist(p, joint), p))
                braces.append(roof.Bar(f'{chord.group} top restraint', 'chord_brace', joint, target))
        self.set_bars([*self.bars.values(), *braces])

    def section(self, member):
        role = self.bars[member].role
        if role == 'chord_brace':
            return BRACE
        if self.closed_sections:
            if self.light_closed:
                if role == 'end_rafter':
                    return RIDGE
                bar = self.bars[member]
                if role == 'purlin' and math.dist(bar.start, bar.end) <= 60:
                    return SHORT_CHANNEL_REPLACEMENT
            replacement = {'web': BRACE, 'purlin': CHANNEL_REPLACEMENT,
                           'end_rafter': END_RAFTER, 'seat': END_SEAT}.get(role)
            if replacement is not None:
                return replacement
        if self.tubes and role == 'bottom':
            return BOTTOM
        if self.seat_ridge:
            if role == 'ridge':
                return RIDGE
            if role == 'seat':
                return SEAT
            if role == 'top' and self.bars[member].group.startswith('Hip'):
                return BOTTOM
        return super().section(member)

    def role_label(self, role):
        return 'diagonal' if role == 'chord_brace' else super().role_label(role)

    def unbraced_length(self, member, segment, parent_length):
        if not self.credit_braces or member not in self.brace_points:
            return super().unbraced_length(member, segment, parent_length)
        chord = self.bars[member]
        points = [chord.start, *self.brace_points[member], chord.end]
        return max(math.dist(a, b) for a, b in zip(points, points[1:]))


def add_analysis_nodes(model, cap, max_length):
    """Refine the beam mesh without shortening the physical buckling spans."""
    for member, segments in cap.segment_groups.items():
        for segment_index, (bar, _) in enumerate(segments):
            length = math.dist(bar.start, bar.end)
            divisions = math.ceil(length / max_length)
            for i in range(1, divisions):
                point = np.array(bar.start) + i / divisions * (np.array(bar.end) - bar.start)
                model.add_node(f'{member} mesh {segment_index}.{i}', *roof.frame.to_fe(point))


def stability_factors(model):
    """Estimate the first elastic buckling multiplier about each strength load state."""
    free, _, _ = Analysis._partition_D(model)

    def free_dofs(matrix):
        return matrix.tocsc()[free, :][:, free].tocsc()

    combos = roof.loads.strength_combos(roof.loads.DESIGN_LIVE_CASE)
    elastic = free_dofs(model.Ke(next(iter(combos)), check_stability=False))
    inverse = LinearOperator(elastic.shape, matvec=splu(elastic).solve)
    start = np.random.default_rng(22).normal(size=elastic.shape[0])
    factors = {}
    for case in combos:
        geometric = free_dofs(model.Kg(case, first_step=False))
        eigenvalues = eigsh(-geometric, k=1, M=elastic, Minv=inverse, which='LA',
                           v0=start, return_eigenvectors=False, tol=1e-6)
        if eigenvalues[0] > 0:
            factors[case] = float(1 / eigenvalues[0])
    return factors


def trial(openscad, name, second_order, deck_shear=DECK_SHEAR, max_element_length=None,
          audit_stability=False):
    closed = name in {'closed-sections', 'light-closed'}
    cap = TrialCap(openscad, bridge=name in {'bridging', 'bridging-and-seats'},
                   tubes=closed or name in {'tube-bottoms', 'tube-and-seats', 'stabilized-hip'},
                   seat_ridge=closed or name in {'bridging-and-seats', 'tube-and-seats', 'stabilized-hip'},
                   upper_restraint=name == 'stabilized-hip', closed_sections=closed,
                   light_closed=name == 'light-closed')
    def capture_model(builder):
        capture_model.model = builder.model
        if max_element_length is not None:
            add_analysis_nodes(builder.model, cap, max_element_length)

    result = roof.run(cap, deck_shear, second_order=second_order,
                      exposure=roof.ACCEPTED_WIND_EXPOSURE, configure=capture_model)
    result['max_cap_element_length_in'] = max_element_length
    if audit_stability:
        if second_order:
            raise ValueError('The buckling estimate requires the first-order load state')
        result['elastic_buckling_factors'] = stability_factors(capture_model.model)
    # These lengths require effective braces and anchorage. Show both the
    # modeled load path and the comparison with no reduction in length.
    if cap.brace_points:
        cap.credit_braces = False
        combos = roof.loads.strength_combos(roof.loads.DESIGN_LIVE_CASE)
        no_credit = cap.outcomes(capture_model.model, combos)
        result['braced_chords_full_length_ratios'] = {
            member: no_credit[member]['dcr'] for member in cap.brace_points}
        cap.credit_braces = True
        result['chord_brace_points'] = cap.brace_points
    return cap, result


def old_flat(openscad, *, match_cap_area=False, audit_stability=False):
    cap = roof.Cap(openscad)

    class FlatLoads(roof.loadcases.LoadBuilder):
        def _strip_true_area(self, strip, surface):
            area = super()._strip_true_area(strip, surface)
            if match_cap_area and surface.name == 'upper_roof':
                area *= cap.area / surface.plan_area_ft2
            return area

    def factory(*args):
        builder = FlatLoads(*args)
        factory.model = builder.model
        return builder

    result = roof.analysis.run(cap.frame, cap.params, roof.loads.DESIGN_LIVE_CASE,
                              exposure=roof.ACCEPTED_WIND_EXPOSURE, load_builder=factory)
    if not result.stable:
        raise ValueError(result.message)
    output = {
        'members': {member: asdict(result.members[member]) for member in sorted(cap.removed)},
        'applied': result.applied,
        'equilibrium': result.equilibrium,
    }
    if audit_stability:
        output['elastic_buckling_factors'] = stability_factors(factory.model)
    return output


def write_view(openscad, output, cap, result, description):
    output.mkdir(parents=True, exist_ok=True)
    rows, added = roof.display_frame(cap)
    for name, bar in cap.bars.items():
        if bar.role == 'chord_brace':
            added[name]['color'] = '#9a5327'
        elif cap.section(name) != roof.SECTIONS[bar.role]:
            added[name]['color'] = '#276579'
    model = output / 'garage.scad'
    roof.cad.write_scad(model, cap.frame, cap.cuts, added_frame=rows, hidden_frame=cap.removed)
    roof.cad.export_models(
        openscad, model, output, cap.frame, cap.cuts, results=result['members'],
        added_info=added, hidden_frame=cap.removed,
        view_details=dict(sub=f'{description} · trial · 96 mph Exposure B',
                          models=[], initialPreset='frame'),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--openscad', default=OPENSCAD)
    parser.add_argument('--trial', choices=('flat', 'flat-matched-area', 'baseline', 'bridging', 'tube-bottoms',
                                           'bridging-and-seats', 'tube-and-seats',
                                           'stabilized-hip', 'closed-sections', 'light-closed'), required=True)
    parser.add_argument('--second-order', action='store_true')
    parser.add_argument('--deck-shear', type=float, default=DECK_SHEAR, help='Deck shear stiffness in lb/in')
    parser.add_argument('--max-element-length', type=float, help='Maximum cap beam mesh length in inches')
    parser.add_argument('--audit-stability', action='store_true', help='Estimate elastic buckling factors')
    parser.add_argument('--view', type=Path, help='Export a trial three.js viewer')
    args = parser.parse_args()
    if args.trial in {'flat', 'flat-matched-area'}:
        result = old_flat(args.openscad, match_cap_area=args.trial == 'flat-matched-area',
                          audit_stability=args.audit_stability)
    else:
        cap, result = trial(args.openscad, args.trial, args.second_order,
                            args.deck_shear, args.max_element_length, args.audit_stability)
        if args.view:
            descriptions = {'tube-and-seats': 'Tube chords and reinforced seats',
                            'stabilized-hip': 'Tube chords and upper hip restraints',
                            'closed-sections': 'Closed-section roof framing',
                            'light-closed': 'Lighter closed-section roof framing'}
            write_view(args.openscad, args.view, cap, result, descriptions.get(args.trial, 'Roof chord study'))
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')


if __name__ == '__main__':
    main()
