// Frame profiles follow the structural model's nominal display envelopes.
// The model axes are X east, Y north, Z up. Dimensions here are in inches.
function frame_member(id) = frame_members[search([id], frame_members)[0]];
function member_start(id) = frame_member(id)[1];
function member_end(id) = frame_member(id)[2];
function member_width(id) = frame_member(id)[4];
function member_depth(id) = frame_member(id)[5];
function steel_top(id) = member_start(id).z + member_depth(id) / 2;

module section_profile(family, width, depth, flange, web) {
    if (family == "W") {
        w = width / 2;
        d = depth / 2;
        t = web / 2;
        // One polygon stays continuous through both flange-to-web junctions.
        polygon([[-w,-d], [w,-d], [w,-d+flange], [t,-d+flange],
                 [t,d-flange], [w,d-flange], [w,d], [-w,d],
                 [-w,d-flange], [-t,d-flange], [-t,-d+flange], [-w,-d+flange]]);
    } else if (family == "angle") {
        w = width / 2;
        t = flange;
        polygon([[-w,-w], [w,-w], [w,-w+t], [-w+t,-w+t], [-w+t,w], [-w,w]]);
    } else if (family == "channel") {
        w = width / 2;
        d = depth / 2;
        t = flange;
        lip = web;
        polygon([[-w,-d], [w,-d], [w,-d+lip], [w-t,-d+lip],
                 [w-t,-d+t], [-w+t,-d+t], [-w+t,d-t], [w-t,d-t],
                 [w-t,d-lip], [w,d-lip], [w,d], [-w,d]]);
    } else if (family == "tee") {
        translate([0, (width - flange) / 2]) square([depth, flange], center=true);
        translate([0, -flange / 2]) square([2 * flange, width - flange], center=true);
    } else {
        square([width, depth], center=true);
    }
}

module straight_member(a, b, family, width, depth, flange, web) {
    along = (b - a) / norm(b - a);
    ref = abs(along.z) > 0.98 ? [1,0,0] : [0,0,1];
    side = cross(ref, along) / norm(cross(ref, along));
    up = cross(along, side);
    multmatrix([[side.x, up.x, along.x, a.x],
                [side.y, up.y, along.y, a.y],
                [side.z, up.z, along.z, a.z]])
        linear_extrude(height=norm(b - a))
            section_profile(family, width, depth, flange, web);
}

module bevelled_rafter(station, profile, width) {
    // Cut profile is specified in the model's XZ plane.
    translate([0, station + width / 2, 0]) rotate([90,0,0])
        linear_extrude(height=width) polygon(profile);
}

module garage_frame(id="") {
    hidden = is_undef(frame_hidden) ? [] : frame_hidden;
    for (row = frame_members)
        if ((id == "" || row[0] == id) && !len([for (name = hidden) if (name == row[0]) name])) {
            if (len(row[8]))
                bevelled_rafter(row[8][0], row[8][1], row[4]);
            else
                straight_member(row[1], row[2], row[3], row[4], row[5], row[6], row[7]);
        }
}
