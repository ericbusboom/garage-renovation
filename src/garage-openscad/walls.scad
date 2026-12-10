// Wall schedule and solid geometry. X east, Y north, Z up, in inches.
wall_thickness = 2;
post_half = 2.5;
shed_wall_thickness = 5;
loft_split = 112.5;
loft_deck_thickness = 0.75;
stair_head = 128;
decor_post_width = 3;
jamb_width = 2;
cut_overlap = 0.01;
revised_shed = !is_undef(southeast_door);

function shed_west_inset() = is_undef(shed_west_wall_inset) ? 0 : shed_west_wall_inset;
function shed_west_edge() = revised_shed ? southeast_door[1] : member_start("S1").x;

function rectangle(a, b, sill, head) = [[a,sill], [b,sill], [b,head], [a,head]];
function outside(face, direction) = direction > 0 ? [face, face + wall_thickness]
                                                  : [face - wall_thickness, face];
// Coordinates within a panel are along-wall and up. Extrusion is across the wall.
module panel(axis, across, outline) {
    transform = axis == "x" ? [[0,0,1,across[0]], [1,0,0,0], [0,1,0,0]]
                           : [[1,0,0,0], [0,0,-1,across[1]], [0,1,0,0]];
    multmatrix(transform)
        linear_extrude(height=across[1] - across[0]) polygon(outline);
}

module retained_wall(axis, across, start, end, top, openings, kind) {
    cuts = [for (opening = openings)
        if (opening[0] >= start && opening[1] <= end) opening];
    if (kind == "walls")
        difference() {
            panel(axis, across, rectangle(start, end, 0, top));
            for (opening = cuts)
                panel(axis, [across[0] - cut_overlap, across[1] + cut_overlap],
                      rectangle(opening[0], opening[1],
                                opening[2] == 0 ? -cut_overlap : opening[2], opening[3]));
        }
    for (opening = cuts)
        if ((opening[2] == 0 && kind == "doors") || (opening[2] > 0 && kind == "glazing"))
            panel(axis, [across[0] + 1, across[1] - 1],
                  rectangle(opening[0], opening[1], opening[2], opening[3]));
}

module south_entry_leaf() {
    height = [for (opening = south_openings) if (opening[2] == 0) opening[3]][0];
    translate([southeast_door[0], southeast_door[2], 0])
        cube([southeast_door[1] - southeast_door[0], southeast_door[3], height]);
}

slope_ends = [member_start("W.slope"), member_end("W.slope")];
function solar_soffit(y) = slope_ends[0].z + 1.8 + (y - slope_ends[0].y) *
    (slope_ends[1].z - slope_ends[0].z) / (slope_ends[1].y - slope_ends[0].y);
lean_high = [member_start("BE.upper").x + member_width("BE.upper") / 2,
             max(member_start("BE.upper").z, member_end("BE.upper").z) + member_depth("BE.upper") / 2];
lean_low = [member_start("BE").x + member_width("BE") / 2, steel_top("BE")];
function lean_soffit(x) = lean_high.y + (x - lean_high.x) *
    (lean_low.y - lean_high.y) / (lean_low.x - lean_high.x);

function stair_partition_thickness() = [member_start("BWI").x-wall_thickness, member_start("BWI").x];
function stair_partition_outline() =
    let(y = member_start("BWI").y, z = steel_top("BWI"),
        clerestory = roof_clerestory(), sill = solar_soffit(clerestory)-1.8)
    [[y,z], [stair_head,z], [stair_head,sill], [clerestory,sill], [y,solar_soffit(y)-3]];

module stair_mural() {
    x = stair_partition_thickness()[0] - 0.05;
    panel("x", [x, x + 0.01], stair_partition_outline());
}

module garage_walls(kind="walls", id="") {
    west = member_start("BW").x;
    east_upper = member_start("BE.upper").x;
    east = member_start("BE").x;
    south = member_start("B-SO").y;
    north = member_start("B-N").y;
    clerestory = slope_ends[1].y;
    roof_top = flat_roof_top();
    loft_top = steel_top("B-1") + loft_deck_thickness;
    be_top = steel_top("BE");
    north_soffit = member_start("B-N").z - member_depth("B-N") / 2;
    w3 = member_start("W3").y;
    w1 = member_start("W1").y;
    s3 = member_start("S3").y;
    shifted_door = !is_undef(north_door_trial);
    n1 = member_start("N1").x;
    nm2 = shifted_door ? n1 : member_start("N-M2").x;
    nm = member_start("N-M").x;
    n2 = member_start("N2").x;
    en2 = member_start("E-N2").x;
    jamb = (n1 + n2) / 2;
    lower_left = shifted_door ? north_door_trial[0] : n1 + post_half;
    lower_right = shifted_door ? north_door_trial[1] : n2 - post_half;
    // Show the meeting seam of the lower leaves without a center post.
    center_half = shifted_door ? north_door_trial[2] : jamb_width/2;
    upper_left = shifted_door ? lower_left : nm2+1.5;
    upper_right = shifted_door ? jamb-center_half : nm-1.5;
    upper_head = shifted_door ? loft_top+north_soffit : roof_top;
    shed_west = shed_west_edge() + shed_west_inset();
    shed_east = max(member_start("S1").x, member_start("E-S2").x);
    shed_south = member_start("S1").y;
    wi = west + post_half;
    ni = north - post_half;
    eui = east_upper - post_half;
    ei = east - post_half;
    nw = outside(ni, 1);
    ww = outside(wi, -1);
    ew = outside(ei, 1);
    euw = outside(eui, 1);
    west_glass = [wi - wall_thickness + 0.5, wi - 0.5];
    door_y = [ni, ni + wall_thickness - 0.5];
    stops = concat([west], [for (i = [1:5]) member_start(str("CT.mullion.", i)).x], [east_upper]);
    cy = clerestory + 1.25;
    assert(member_start("E-S2").y == shed_south, "Shed posts must share the south wall line");

    panels = [
        ["WL2", "walls", "x", ww, rectangle(w3, north, 0, loft_split)],
        ["WU1", "walls", "x", ww, [[south,loft_split], [w1,loft_split], [w1,solar_soffit(w1)], [south,solar_soffit(south)]]],
        ["WU2", "glazing", "x", west_glass, [[w1,loft_top], [clerestory,loft_top], [clerestory,solar_soffit(clerestory)], [w1,solar_soffit(w1)]]],
        ["WU3", "glazing", "x", west_glass, rectangle(clerestory, stair_head - decor_post_width / 2, loft_top, roof_top)],
        ["WU3B", "walls", "x", ww, rectangle(stair_head, w3, loft_split, roof_top)],
        ["WU4", "walls", "x", ww, rectangle(w3, north, loft_split, roof_top)],
        ["IU1", "walls", "x", stair_partition_thickness(), stair_partition_outline()],
        ["NL1", "walls", "y", nw, rectangle(west, n1, 0, loft_split)],
        ["NL2", "doors", "y", door_y, rectangle(lower_left, jamb-center_half, 0, north_soffit)],
        ["NL3", "doors", "y", door_y, rectangle(jamb+center_half, lower_right, 0, north_soffit)],
        ["NL4", "walls", "y", nw, rectangle(n2, en2, 0, be_top)],
        ["NU1", "walls", "y", nw, rectangle(west, nm2, loft_split, roof_top)],
        ["NU2", "doors", "y", door_y, rectangle(upper_left, upper_right, loft_top, upper_head)],
        if (shifted_door)
            ["NU2H", "walls", "y", nw, rectangle(upper_left, upper_right, upper_head, roof_top)],
        ["NU3", "walls", "y", nw, rectangle(shifted_door ? upper_right : nm, n2, loft_split, roof_top)],
        ["NU4", "walls", "y", nw, [[east_upper,loft_split], [ei,loft_split], [ei,lean_soffit(ei)], [east_upper,lean_soffit(east_upper)]]],
        ["EL1", "walls", "x", outside(shed_east - shed_wall_thickness, 1), rectangle(shed_south, 0, 0, be_top)],
        ["EL3", "walls", "x", ew, rectangle(existing_length, north, 0, be_top)],
        ["EU1", "walls", "x", euw, [[south,loft_split], [s3,loft_split], [s3,solar_soffit(s3)], [south,solar_soffit(south)]]],
        ["EU2", "walls", "x", euw, [[s3,loft_split], [clerestory,loft_split], [clerestory,solar_soffit(clerestory)], [s3,solar_soffit(s3)]]],
        ["EU3", "walls", "x", euw, rectangle(clerestory, w3, loft_split, roof_top)],
        ["EU4", "walls", "x", euw, rectangle(w3, north, loft_split, roof_top)],
        ["SL1", "walls", "y", outside(w3 + post_half, -1), rectangle(west, 0, 0, loft_split)],
        ["SL3", "walls", "y", outside(shed_south + shed_wall_thickness, -1), rectangle(shed_west + (shed_west_inset() > 0 ? cut_overlap : 0), shed_east, 0, be_top)],
        ["SU1", "walls", "y", outside(south + post_half, -1), rectangle(west, east_upper, loft_split, solar_soffit(south + post_half - wall_thickness))],
        ["SU8", "walls", "y", outside(s3 + post_half, -1),
         [[east_upper,loft_split], [ei,loft_split], [ei,lean_soffit(ei)], [east_upper,lean_soffit(east_upper)]]],
        for (i = [0:len(stops)-2])
            [str("SU", i + 2), "glazing", "y", [cy, cy + 1],
             rectangle(stops[i], stops[i+1], solar_soffit(clerestory) - 2, roof_top)]
    ];
    for (row = panels)
        if (row[1] == kind && (id == "" || id == row[0] || (kind == "doors" && id == "north-doors")))
            panel(row[2], row[3], row[4]);

    if (id == "" || id == "WL1")
        retained_wall("x", [0, existing_west_thickness], 0, w3, loft_split, west_openings, kind);
    if (id == "" || id == "EL2")
        retained_wall("x", [existing_width - existing_east_thickness, existing_width],
                      0, existing_length, be_top, east_openings, kind);
    if (id == "" || id == "SL2")
        retained_wall("y", [0, existing_south_thickness], 0,
                      revised_shed ? southeast_door[0] : existing_width, loft_split, south_openings, kind);
    if (revised_shed && kind == "walls" && (id == "" || id == "shed-west"))
        panel("x", [shed_west, shed_west + southeast_wall_thickness],
              rectangle(shed_south, existing_south_thickness, 0,
                        member_start("Shed west beam").z - member_depth("Shed west beam") / 2));
    if (revised_shed && shed_west_inset() > 0 && kind == "walls" && (id == "" || id == "shed-return"))
        panel("y", [0, existing_south_thickness],
              rectangle(southeast_door[1], shed_west + cut_overlap, 0,
                        member_start("B-S").z - member_depth("B-S") / 2));
    if (revised_shed && kind == "doors" && (id == "" || id == "south-entry"))
        south_entry_leaf();

    // Door stop and stairwell-window post are enclosure details.
    if (kind == "walls" && (id == "" || id == "NJ"))
        panel("y", [north - post_half, north + post_half],
              rectangle(jamb - jamb_width / 2, jamb + jamb_width / 2, 0, north_soffit));
    if (kind == "walls" && (id == "" || id == "WP1"))
        panel("x", [west - decor_post_width / 2, west + decor_post_width / 2],
              rectangle(stair_head - decor_post_width / 2, stair_head + decor_post_width / 2,
                        steel_top("BW"), member_start("W.top").z - member_depth("W.top") / 2));
}
