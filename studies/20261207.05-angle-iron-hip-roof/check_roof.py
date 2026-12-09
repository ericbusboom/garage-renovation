"""Screen the upper hip cap in PyNite using the truss centerlines from OpenSCAD."""
import argparse
from collections import defaultdict
from dataclasses import dataclass
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

import numpy as np

from build_angle_view import HERE, write_model

from build import run_openscad
from frame import build as build_frame, to_fe
import loads
import sections
from Pynite import FEModel3D

E = 29_000_000
G = 11_200_000
STEEL_WEIGHT = 490 / 1728
ROWS = 6
GROUPS = ('Cross W', 'Cross E', 'Hip SW', 'Hip SE', 'Hip NE', 'Hip NW')
CORNERS = ('SW', 'SE', 'NE', 'NW')
CASE_FACTORS = {
    'gravity': {'D': 1.2, 'Lr': 1.6},
    'service': {'D': 1, 'Lr': 1},
    **{f'uplift {zone}': {'D': 0.9, zone: 1} for zone in ('all', 'west', 'east', 'south', 'north')},
}
# The frame and purlins are weighed by PyNite. Keep only the project cladding,
# insulation, flashing and miscellaneous allowances as superimposed dead load.
CLADDING_PSF = next(weight for label, weight in loads.DEAD_BUILDUP['upper_roof']
                     if label.startswith('aluminium standing-seam'))
SKIN_DEAD_PSF = sum(weight for label, weight in loads.DEAD_BUILDUP['upper_roof']
                    if label not in {'low hip cap framing', 'purlins and clips'})


@dataclass(frozen=True)
class Bar:
    group: str
    role: str
    start: tuple
    end: tuple


@dataclass(frozen=True)
class Profile:
    area: float
    iy: float
    iz: float
    j: float
    sy: float
    sz: float
    fy: float

    def compression(self, length):
        fe = np.pi**2 * E * min(self.iy, self.iz) / self.area / length**2
        fcr = 0.658**(self.fy / fe) * self.fy if self.fy / fe <= 2.25 else 0.877 * fe
        return 0.9 * fcr * self.area


def angle_profile(leg, thickness=0.1875):
    # Two nonoverlapping rectangles about their shared centroid.
    pieces = [(leg, thickness, leg / 2, thickness / 2),
              (thickness, leg - thickness, thickness / 2, (leg + thickness) / 2)]
    area = sum(b * h for b, h, _, _ in pieces)
    c = sum(b * h * x for b, h, x, _ in pieces) / area
    i = sum(b * h**3 / 12 + b * h * (y - c)**2 for b, h, _, y in pieces)
    ixy = sum(b * h * (x - c) * (y - c) for b, h, x, y in pieces)
    imin = i - abs(ixy)
    radius = max(np.hypot(x-c, y-c) for x, y in ((leg,0), (leg,thickness), (0,0)))
    # Weak principal inertia in both directions is a screening stiffness proxy.
    return Profile(area, imin, imin, (2 * leg - thickness) * thickness**3 / 3,
                   imin / radius, imin / radius, 36_000)


def tube_profile(width, depth, thickness):
    # The legacy section integrator's first dimension feeds PyNite's Iz.
    # Vertical gravity bends about z, so put the installed depth there.
    tube = sections.hss_rect(depth, width, thickness)
    return Profile(tube.A, tube.Iy, tube.Iz, tube.J, tube.Iy/(width/2), tube.Iz/(depth/2), 46_000)


def point(p):
    return tuple(round(float(v), 2) for v in p)


def row_points(start, end, divisions):
    return [point(row) for row in np.linspace(start, end, divisions + 1)]


def area_xy(points):
    xy = np.array(points)[:, :2]
    return abs(np.dot(xy[:, 0], np.roll(xy[:, 1], -1))
               - np.dot(xy[:, 1], np.roll(xy[:, 0], -1))) / 288


def read_layout(openscad):
    with TemporaryDirectory(prefix='garage-roof-check-') as temp:
        model = Path(temp) / 'roof.scad'
        frame = write_model(model)
        output = run_openscad(openscad, ['--export-format', 'echo', '-o', '-',
                                         '-D', 'part="layout"'], model)
    return json.loads(next(line[6:] for line in output.splitlines() if line.startswith('ECHO: '))), frame


def layout(data, end_rafter_stations=None, subdivisions=ROWS, deck_cells=None, *, ridge_tie=False,
           row_fractions=None):
    cap, cross, hips, bottom_z, lower_ridge = data
    main = [Bar(name, role, point(a), point(b))
            for name, truss in zip(GROUPS, cross + hips) for role, a, b in truss]
    peaks = [point(truss[0][2]) for truss in cross]
    hip_lines = [np.array(truss[0][1:]) for truss in hips]
    def rows(start, end):
        if row_fractions is None:
            return row_points(start, end, subdivisions)
        a, b = np.array(start), np.array(end)
        return [point(a + fraction*(b-a)) for fraction in row_fractions]

    hip_rows = [rows(*line) for line in hip_lines]
    cross_south = [rows(*truss[0][1:]) for truss in cross]
    cross_north = [rows(*reversed(truss[1][1:])) for truss in cross]

    # Each bay is between downslope supports. The purlin rows are parallel to the eave.
    faces = {
        'south': ([hip_rows[0], *cross_south, hip_rows[1]], (0, 1, 5, 4)),
        'north': ([hip_rows[3], *cross_north, hip_rows[2]], (3, 2, 5, 4)),
        'west': ([hip_rows[0], hip_rows[3]], (0, 3, 4)),
        'east': ([hip_rows[1], hip_rows[2]], (1, 2, 5)),
    }
    end_seats = {}
    for side, station in (end_rafter_stations or {}).items():
        lines, _ = faces[side]
        heel = point((lines[0][0][0], station, lines[0][0][2]))
        peak = lines[0][-1]
        lines.insert(1, rows(heel, peak))
        main.append(Bar(f'{side} end rafter', 'end_rafter', heel, peak))
        seat = point((*heel[:2], bottom_z))
        main.append(Bar(f'{side} end rafter', 'seat', seat, heel))
        end_seats[f'{side.title()} eave post'] = seat
    purlins = defaultdict(float)
    braces = []
    for face, (lines, outline) in faces.items():
        scale = area_xy([cap[i] for i in outline]) / area_xy(
            [lines[0][0], lines[-1][0], lines[-1][-1], lines[0][-1]])
        for left, right in zip(lines, lines[1:]):
            for row in range(subdivisions):
                a, b, c, d = left[row], right[row], right[row+1], left[row+1]
                strip = scale * area_xy([a,b,c,d])
                # At a triangular tip the peak is an actual nodal reaction point.
                purlins[face, a, b] += strip / 2
                purlins[face, d, c] += strip / 2
                if c != d and deck_cells is None:
                    braces.append(Bar(f'{face} plane', 'brace', a, c))
                elif c != d:
                    deck_cells.append((a,b,c,d))

    supports = {}
    for i, line in enumerate(hip_rows):
        supports[f'Corner {CORNERS[i]}'] = point((*line[0][:2], bottom_z))
    for side, rows in (('Clerestory', cross_south), ('North beam', cross_north)):
        for direction, line in zip(('west', 'east'), rows):
            supports[f'{side} {direction}'] = point((*line[0][:2], bottom_z))
    main.append(Bar('Center ridge', 'ridge', *peaks))
    if ridge_tie:
        main.append(Bar('Lower ridge tie', 'ridge_tie', *map(point, lower_ridge)))
    return main, purlins, braces, supports | end_seats


def split_members(bars, points):
    """Split continuous chords at web and purlin joints, retaining each parent span."""
    xyz = np.array(sorted(points))
    for bar in bars:
        start, end = map(np.array, (bar.start, bar.end))
        direction = end - start
        length = np.linalg.norm(direction)
        t = (xyz - start) @ direction / length**2
        distance = np.linalg.norm(xyz - start - t[:, None] * direction, axis=1)
        stations = sorted((float(t[i]), tuple(xyz[i])) for i in
                          np.flatnonzero((distance <= 0.012) & (t > 0.0001) & (t < 0.9999)))
        chain = [bar.start, *(p for _, p in stations), bar.end]
        for a, b in zip(chain, chain[1:]):
            yield Bar(bar.group, bar.role, a, b), length


def axial_mechanisms(bars, supports):
    nodes = {p for bar, _ in bars for p in (bar.start, bar.end)}
    free = {p: i for i, p in enumerate(sorted(nodes - set(supports.values())))}
    matrix = np.zeros((len(bars), len(free) * 3))
    for row, (bar, _) in enumerate(bars):
        delta = np.subtract(bar.end, bar.start)
        unit = delta / np.linalg.norm(delta)
        for p, sign in ((bar.start, -1), (bar.end, 1)):
            if p in free:
                col = 3 * free[p]
                matrix[row, col:col+3] += sign * unit
    return matrix.shape[1] - int(np.linalg.matrix_rank(matrix, tol=0.001))


def build_loads(model, names, purlins, bar_names, suction, deck_dead_psf):
    totals = defaultdict(float)
    for (face, a, b), area in purlins.items():
        pressures = {'D': -(SKIN_DEAD_PSF + deck_dead_psf), 'Lr': -loads.ROOF_LIVE, 'all': suction}
        pressures.update({side: suction if face == side else suction / 2
                          for side in ('west', 'east', 'south', 'north')})
        key = tuple(sorted((a,b)))
        for case, pressure in pressures.items():
            force = area * pressure
            totals[case] += force
            if a == b:
                model.add_node_load(names[a], 'FY', force, case)
            else:
                load = force / np.linalg.norm(np.subtract(b,a))
                model.add_member_dist_load(bar_names[key], 'FY', load, load, case=case)
    model.add_member_self_weight('FY', -1, 'D')
    steel_weight = sum(m.L() * m.section.A * STEEL_WEIGHT for m in model.members.values())
    totals['D'] -= steel_weight
    return totals, steel_weight


def solve(main, purlins, braces, supports, suction, chord_leg, web_leg, *,
          profiles=None, deck_cells=(), deck_shear=0, deck_dead_psf=0):
    points = {p for _, a, b in purlins for p in (a,b)}
    points.update(p for bar in main for p in (bar.start, bar.end))
    segments = list(split_members(main, points))
    main_keys = {tuple(sorted((bar.start, bar.end))) for bar, _ in segments}
    purlin_bars = [Bar('Panel support', 'purlin', a, b) for a, b in sorted({
        tuple(sorted((a,b))) for _, a, b in purlins if a != b} - main_keys)]
    profile_of = {
        'top': angle_profile(chord_leg), 'bottom': angle_profile(chord_leg),
        'ridge': angle_profile(chord_leg), 'web': angle_profile(web_leg),
        'ridge_tie': angle_profile(chord_leg),
        'purlin': tube_profile(2, 4, 0.125), 'brace': tube_profile(1.5, 1.5, 0.125),
        'end_rafter': tube_profile(2, 4, 0.1875), 'seat': tube_profile(2, 2, 0.125),
    }
    profile_of.update(profiles or {})
    model = FEModel3D()
    model.add_material('Steel', E, G, 0.3, STEEL_WEIGHT)
    for role, profile in profile_of.items():
        model.add_section(role, profile.area, profile.iy, profile.iz, profile.j)
    names = {p: f'N{i}' for i, p in enumerate(sorted(points))}
    for p, name in names.items():
        model.add_node(name, *to_fe(p))
    for p in supports.values():
        model.def_support(names[p], True, True, True)
    bar_names = {}
    schedule = {}
    for index, (bar, parent_span) in enumerate(segments + [(bar, None) for bar in purlin_bars + braces]):
        name = f'{bar.group}/{bar.role}/{index}'
        model.add_member(name, names[bar.start], names[bar.end], 'Steel', bar.role)
        if bar.role in {'web', 'purlin', 'brace', 'ridge_tie'}:
            model.def_releases(name, Ryi=True, Rzi=True, Rxj=True, Ryj=True, Rzj=True)
        bar_names[tuple(sorted((bar.start, bar.end)))] = name
        length = model.members[name].L()
        # The lower chord has no intermediate lateral bridging in this trial.
        buckling_span = parent_span if bar.role == 'bottom' else length
        schedule[name] = (bar, buckling_span)
    if deck_shear:
        # Equivalent membrane stiffness, varied independently of the deck dead load.
        # The thin shell has negligible bending stiffness relative to the purlins.
        thickness = 0.03
        shear_modulus = deck_shear / thickness
        model.add_material('Deck membrane', 2.6 * shear_modulus, shear_modulus, 0.3, 0)
        for i, cell in enumerate(deck_cells):
            model.add_quad(f'Deck {i}', *(names[p] for p in cell), thickness, 'Deck membrane')
    totals, steel_weight = build_loads(model, names, purlins, bar_names, suction, deck_dead_psf)
    for name, factors in CASE_FACTORS.items():
        model.add_load_combo(name, factors)
    model.analyze_linear(check_stability=True)
    cases = results(model, names, schedule, supports, totals, profile_of)
    purlin_checks = []
    for member, (bar, _) in schedule.items():
        if bar.role != 'purlin':
            continue
        m = model.members[member]
        span = m.L()
        length = np.linalg.norm(np.subtract(bar.end, bar.start))
        key = tuple(sorted((bar.start, bar.end)))
        area = sum(v for (_, a, b), v in purlins.items() if tuple(sorted((a,b))) == key)
        line_load = area * (SKIN_DEAD_PSF + deck_dead_psf + loads.ROOF_LIVE) / length
        line_load += m.section.A * STEEL_WEIGHT
        estimate = 5 * line_load * span**4 / (384 * E * m.section.Iz)
        prediction = abs(m.rel_deflection('dy', span/2, 'service'))
        if not np.isclose(estimate, prediction, rtol=0.001, atol=0.0001):
            raise ValueError(f'{member} failed the simple-beam deflection check')
        purlin_checks.append(dict(member=member, span_in=round(span, 2),
                                  tributary_area_sf=round(area, 3),
                                  cladding_lb=round(area * CLADDING_PSF, 2),
                                  other_roof_dead_lb=round(area * (SKIN_DEAD_PSF + deck_dead_psf - CLADDING_PSF), 2),
                                  member_self_weight_lb=round(length * m.section.A * STEEL_WEIGHT, 2),
                                  roof_live_lb=round(area * loads.ROOF_LIVE, 2),
                                  service_load_lb_per_ft=round(line_load*12, 2),
                                  strong_inertia_in4=round(m.section.Iz, 4),
                                  cladding_only_midspan_in=round(float(estimate * area * CLADDING_PSF /
                                                                       (length * line_load)), 4),
                                  calculated_midspan_in=round(float(estimate), 4),
                                  pynite_midspan_in=round(prediction, 4)))
    governing_purlin = max(purlin_checks, key=lambda row: row['calculated_midspan_in'])
    max_span = max(model.members[name].L() for name, (bar, _) in schedule.items() if bar.role == 'purlin')
    return dict(max_panel_support_span_in=round(max_span, 2),
                panel_support_piece_count=len(purlin_bars),
                steel_weight_lb=round(steel_weight, 1), total_dead_weight_lb=round(-totals['D'], 1),
                purlin_hand_check=governing_purlin,
                cases=cases)


def results(model, names, schedule, supports, totals, profile_of):
    cases = {}
    for combo, factors in CASE_FACTORS.items():
        vertical = {label: model.nodes[names[p]].RxnFY[combo] for label, p in supports.items()}
        reactions = {label: [getattr(model.nodes[names[p]], f'RxnF{axis}')[combo] for axis in 'XYZ']
                     for label, p in supports.items()}
        applied = sum(totals[case] * factor for case, factor in factors.items())
        if np.linalg.norm(np.sum(list(reactions.values()), axis=0) + [0, applied, 0]) > 0.05:
            raise ValueError(f'Force imbalance in {combo}')
        node_displacements = [abs(node.DY[combo]) for node in model.nodes.values()]
        checks = defaultdict(list)
        for name, (bar, length) in schedule.items():
            member = model.members[name]
            profile = profile_of[bar.role]
            compression = max(0, member.max_axial(combo))
            tension = max(0, -member.min_axial(combo))
            my = max(abs(member.max_moment('My', combo)), abs(member.min_moment('My', combo)))
            mz = max(abs(member.max_moment('Mz', combo)), abs(member.min_moment('Mz', combo)))
            bending = np.hypot(my / profile.sy, mz / profile.sz) / (0.9 * profile.fy)
            ratio = max(compression / profile.compression(length),
                        tension / (0.9 * profile.fy * profile.area)) + bending
            checks[bar.role].append(dict(member=name, length_in=round(length, 2),
                                         compression_lb=round(compression),
                                         tension_lb=round(tension), screen_ratio=round(float(ratio), 3),
                                         axial_compression_ratio=round(float(compression / profile.compression(length)), 3),
                                         major_moment_lb_in=round(mz)))
        spans = [model.members[n] for n, (bar, _) in schedule.items() if bar.role == 'purlin']
        relative = [(m.L(), abs(m.rel_deflection('dy', m.L() / 2, combo))) for m in spans]
        cases[combo] = dict(
            applied_vertical_lb=round(applied, 1), seat_reaction_lb={n: round(v, 1) for n, v in vertical.items()},
            seat_reactions_xyz_pynite_lb={n: [round(v, 4) for v in xyz] for n, xyz in reactions.items()},
            peak_node_deflection_in=round(max(node_displacements), 3),
            peak_purlin_midspan_deflection_in=round(max(d for _, d in relative), 3),
            worst_purlin_span_over_midspan_deflection=round(1 / max(d / span for span, d in relative)),
            limiting_by_role={role: max(data, key=lambda item: item['screen_ratio']) for role, data in checks.items()},
        )
    return cases


def eave_post_stations(frame):
    stations = {}
    for side, edge, post in (('west', 'W.top', 'W3'), ('east', 'E.top', 'E.W3')):
        nodes = {p for member, a, b in frame.segments if member == edge for p in (a,b)}
        post_nodes = {p for member, a, b in frame.segments if member == post for p in (a,b)}
        station, = nodes & post_nodes
        stations[side] = frame.xyz(station)[1]
    return stations


def receiving_steel(frame, supports, roof_cases):
    """Apply the isolated cap reactions to the retained frame as roof-only load increments."""
    removed = {name for name in frame.members if name.startswith('RF @')} | {'R-W3'}
    model, index = build_frame(frame, omit=removed)
    receivers = {}
    loads_at = {}
    for label, p in supports.items():
        if label.startswith('Clerestory'):
            edge = 'CT.top'
        elif label.startswith('North beam'):
            edge = 'R-W4'
        else:
            west = label.startswith('West') or label in ('Corner SW', 'Corner NW')
            edge = 'W.top' if west else 'E.top'
        target = np.array(to_fe(p))[[0, 2]]
        for name in index[edge]:
            member = model.members[name]
            a = np.array([member.i_node.X, member.i_node.Z])
            b = np.array([member.j_node.X, member.j_node.Z])
            t = np.dot(target - a, b - a) / np.dot(b - a, b - a)
            if -1e-6 <= t <= 1 + 1e-6 and np.linalg.norm(a + t * (b - a) - target) < 0.01:
                loads_at[label] = (name, min(1, max(0, t)) * member.L())
                receivers[edge] = index[edge]
                break
        else:
            raise ValueError(f'Bearing {label} falls outside {edge}')

    for combo, data in roof_cases.items():
        for label, xyz in data['seat_reactions_xyz_pynite_lb'].items():
            member, location = loads_at[label]
            for axis, force in zip('XYZ', xyz):
                model.add_member_pt_load(member, f'F{axis}', -force, location, case=combo)
        model.add_load_combo(combo, {combo: 1})
    model.analyze_linear(check_stability=True)
    values = {}
    for edge, members in receivers.items():
        sec = frame.section_of[edge]
        gravity = max(max(abs(model.members[m].max_moment('Mz', 'gravity')),
                          abs(model.members[m].min_moment('Mz', 'gravity'))) for m in members)
        dy = max(abs(model.members[m].deflection('dy', x, 'service'))
                 for m in members for x in np.linspace(0, model.members[m].L(), 9))
        values[edge] = dict(gravity_major_moment_kip_in=round(gravity/1000, 2),
                            gravity_major_elastic_stress_ksi=round(gravity/sec.Sz/1000, 2),
                            service_vertical_movement_in=round(dy, 3))
    return values


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--openscad', default=shutil.which('openscad') or
                        '/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD')
    args = parser.parse_args()
    raw, frame = read_layout(args.openscad)
    main, purlins, braces, supports = layout(raw)
    stations = eave_post_stations(frame)
    with_rafters = layout(raw, stations)
    bare_points = {p for bar in main for p in (bar.start, bar.end)}
    bare = list(split_members(main, bare_points))
    cap = raw[0]
    half_run = (cap[3][1] - cap[0][1]) / 2
    rise = cap[4][2] - cap[0][2]
    mean_height = (cap[0][2] + cap[4][2]) / 24
    # Uniform vertical suction trial based on the inherited project wind inputs.
    suction = 5 * np.ceil(loads.qz(mean_height) * (1.3 * loads.WIND['G'] + loads.WIND['GCpi']) / 5)
    footing_area = area_xy(cap[:4])
    if any(abs(sum(rows.values()) - footing_area) > 0.1 for rows in (purlins, with_rafters[1])):
        raise ValueError('Panel-strip tributary areas do not cover the cap')
    station = raw[1][0][0]
    improved = solve(*with_rafters, suction, 3, 2)
    data = dict(
        projected_area_sf=round(footing_area, 2), slope_in_12=round(12 * rise / half_run, 3),
        purlin_spacing_on_slope_in=round(np.linalg.norm(np.subtract(station[2], station[1])) / ROWS, 2),
        cladding_dead_psf=CLADDING_PSF, cladding_and_misc_dead_psf=SKIN_DEAD_PSF,
        roof_live_psf=loads.ROOF_LIVE,
        suction_psf=float(suction), bare_axial_mechanisms=axial_mechanisms(bare, supports),
        end_rafter_post_stations_in=stations,
        sections={'baseline_chord': 'L2×2×3/16', 'baseline_web': 'L1½×1½×3/16',
                  'heavier_chord': 'L3×3×3/16', 'heavier_web': 'L2×2×3/16',
                  'purlin': 'HSS 4×2×1/8', 'roof_plane_brace': 'HSS 1½×1½×1/8',
                  'end_rafter': 'HSS 4×2×3/16'},
        trials={
            'drawn_angles': solve(main, purlins, braces, supports, suction, 2, 1.5),
            'heavier_angles': solve(main, purlins, braces, supports, suction, 3, 2),
            'heavier_angles_and_end_rafters': improved,
        },
        receiving_frame_roof_only=receiving_steel(frame, with_rafters[-1], improved['cases']),
    )
    (HERE / 'roof-screen.json').write_text(json.dumps(data, indent=2) + '\n')


if __name__ == '__main__':
    main()
