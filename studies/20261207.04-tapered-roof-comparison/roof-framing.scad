// Coordinates and section dimensions are in inches. STL output is in millimetres.
part = "trusses"; // [webs,flanges,trusses,skin,lean-to]

module web_profile(x, points, thickness) {
    multmatrix([[0,0,1,x-thickness/2], [1,0,0,0], [0,1,0,0]])
        linear_extrude(height=thickness) polygon(points);
}

module tapered_rafter(x, south, north, top, detail) {
    middle = (south+north)/2;
    bottom = [[south,top-end_depth], [middle,top-mid_depth], [north,top-end_depth]];
    if (detail == "webs")
        web_profile(x, concat([for (p=bottom) [p.x,p.y+flange_thickness]],
                             [[north,top-flange_thickness], [south,top-flange_thickness]]), web_thickness);
    else {
        translate([x-flange_width/2,south,top-flange_thickness])
            cube([flange_width,north-south,flange_thickness]);
        web_profile(x, concat(bottom,[for (i=[2:-1:0]) [bottom[i].x,bottom[i].y+flange_thickness]]), flange_width);
    }
}

scale(25.4) {
    if (part == "webs" || part == "flanges")
        for (rafter=rafters) tapered_rafter(rafter[0],rafter[1],rafter[2],rafter[3],part);
    if (part == "trusses")
        for (member=truss_members) {
            // Overlap members at the joint so the rendering mesh stays closed.
            extension = .125 * (member[1]-member[0]) / norm(member[1]-member[0]);
            straight_member(member[0]-extension,member[1]+extension,"HSS",member[2],member[2],0,0);
        }
    if (part == "skin") hip_roof();
    if (part == "lean-to")
        roof_panel([for (v = plan_corners(lean_high.x,lean_low.x,0,roof_north()))
            [v.x,v.y,lean_soffit(v.x)]], lean_thickness);
}
