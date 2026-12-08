// Coordinates and section dimensions are in inches. STL output is in millimetres.
part = "trusses"; // [webs,flanges,trusses,skin,lean-to]

module web_profile(x, points, thickness) {
    multmatrix([[0,0,1,x-thickness/2], [1,0,0,0], [0,1,0,0]])
        linear_extrude(height=thickness) polygon(points);
}

module tapered_rafter(x, top, detail) {
    south = top[0].x;
    north = top[len(top)-1].x;
    bottom = top[0].y-end_depth;
    underside = [for (i=[len(top)-1:-1:0]) [top[i].x,top[i].y-flange_thickness]];
    if (detail == "webs")
        web_profile(x, concat([[south,bottom+flange_thickness],[north,bottom+flange_thickness]],
                              underside), web_thickness);
    else {
        translate([x-flange_width/2,south,bottom])
            cube([flange_width,north-south,flange_thickness]);
        web_profile(x, concat(top,underside), flange_width);
    }
}

scale(25.4) {
    if (part == "webs" || part == "flanges")
        for (rafter=rafters) tapered_rafter(rafter[0],rafter[1],part);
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
