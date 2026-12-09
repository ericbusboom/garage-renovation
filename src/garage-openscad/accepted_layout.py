"""Build the selected southeast layout around the retained decked roof."""

import json

import build as cad
import coupled_roof as roof
import north_doors


DATA = cad.SOURCE.parents[1] / "data/model/accepted-southeast-layout.json"


def southeast_frame(frame, cuts, layout):
    """Return display member replacements. Connections and sizes are provisional."""
    by_name = {row[0]: row for row in cad.frame_data(frame, cuts)}
    door = layout["door"]
    size = layout["shed"]["wall_thickness"]
    x = door["east_jamb"] + size / 2
    _, south_y, _ = by_name["S1"][1]
    _, bs_y, beam_z = by_name["B-S"][1]
    bso_face = south_y + by_name["B-SO"][4] / 2
    bs_face = bs_y - by_name["B-S"][4] / 2
    soffit = beam_z - by_name["B-S"][5] / 2

    s1 = by_name["S1"]
    s1[1] = (x, *s1[1][1:])
    s1[2] = (x, *s1[2][1:])
    braces = [by_name[name] for name in ("BR-S-1", "BR-S-2")]
    for brace in braces:
        for end in (1, 2):
            if brace[end][0] == frame.xyz("S1.base")[0]:
                brace[end] = (x, *brace[end][1:])

    # Show the new members at the documented axes and the beam between the
    # existing beam faces. Their solid envelopes do not assign steel sizes.
    hinge = ["Shed hinge post", (x, bs_y, 0), (x, bs_y, soffit), "HSS", size, size, 0, 0, []]
    beam = ["Shed west beam", (x, bso_face, beam_z), (x, bs_face, beam_z),
            *by_name["B-S"][3:8], []]
    rows = [s1, *braces, hinge, beam]
    info = {row[0]: dict(section="Provisional display envelope", color="#477875",
                         classification="unassigned") for row in rows}
    return rows, info


def build_accepted_layout(openscad, output):
    layout = json.loads(DATA.read_text())
    cap = roof.Cap(openscad)
    doors = north_doors.align(cap.frame, roof.bearing_axis)
    roof_rows, roof_parts = roof.display_frame(cap)
    revised_rows, revised_parts = southeast_frame(cap.frame, cap.cuts, layout)
    rows = [*roof_rows, *revised_rows]
    hidden = cap.removed | {"DOOR-E"}
    model = output / "garage.scad"
    cad.write_scad(model, cap.frame, cap.cuts, added_frame=rows,
                   hidden_frame=hidden, southeast=layout, north_door=north_doors.wall_dimensions(doors))
    cad.export_models(openscad, model, output, cap.frame, cap.cuts, results={},
                      added_info={**roof_parts, **revised_parts}, hidden_frame=hidden,
                      south_entry=layout["door"],
                      view_details={"sub": "Accepted southeast layout · structural review pending"})

    # Record the display geometry separately from the baseline analysis graph.
    by_name = {row[0]: row for row in cad.display_rows(cap.frame, cap.cuts, rows)}
    geometry = dict(units="in", status="display geometry", southeast=layout, north_doors=doors,
                    members={name: dict(start=row[1], end=row[2], family=row[3],
                                        width=row[4], depth=row[5])
                             for name, row in by_name.items() if name not in hidden})
    (output / "geometry.json").write_text(json.dumps(geometry, indent=2) + "\n")
