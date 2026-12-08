// Coordinates and section dimensions are in inches. STL output is in millimetres.
part = "webs"; // [webs,flanges,hips,ties]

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
    if (part == "hips" || part == "ties")
        for (member=hip_members) if (member[3] == part)
            straight_member(member[0],member[1],"HSS",member[2],member[2],0,0);
}
