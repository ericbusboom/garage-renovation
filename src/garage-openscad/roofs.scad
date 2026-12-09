// Roof planes, trim and skylight. Coordinates are x east, y north, z up, in inches.
roof_thickness = 1.5;
lean_thickness = 1.2;
skylight_thickness = 1;
hip_rise = 18;
soffit_overhang = 4;
soffit_thickness = 0.75;
fascia_depth = 4;
fascia_thickness = 1;

function flat_roof_top() = is_undef(steel_fascia) ?
    max([for (id = ["R-W3", "R-W4", "E.top", "W.top"]) steel_top(id)]) : steel_fascia[0];
function plan_corners(x0, x1, y0, y1) = [[x0,y0], [x1,y0], [x1,y1], [x0,y1]];
function roof_west() = member_start("BW").x - post_half;
function roof_east() = member_start("BE.upper").x + post_half;
function roof_south() = member_start("B-SO").y - post_half;
function roof_clerestory() = member_end("W.slope").y;
function roof_north() = member_start("B-N").y + post_half;

// Shear the vertically extruded plan onto its roof plane, preserving thickness.
module roof_panel(outline, thickness) {
    p = outline[0];
    n = cross(outline[1] - p, outline[2] - p);
    a = -n.x / n.z;
    b = -n.y / n.z;
    multmatrix([[1,0,0,0], [0,1,0,0], [a,b,1,p.z-a*p.x-b*p.y]])
        linear_extrude(height=thickness) polygon([for (v = outline) [v.x,v.y]]);
}

// SW, SE, NE, NW, then the two ends of the short ridge.
function hip_cap_points() =
    let(offset = soffit_overhang + fascia_thickness,
        x0 = roof_west() - offset, x1 = roof_east() + offset,
        y0 = roof_clerestory() - post_half - offset, y1 = roof_north() + offset,
        eave = is_undef(steel_fascia) ? flat_roof_top() + fascia_depth : steel_fascia[1],
        ridge = eave + hip_rise,
        half = min(x1-x0, y1-y0) / 2, xm = (x0+x1) / 2, ym = (y0+y1) / 2,
        along_x = x1-x0 > y1-y0)
    [[x0,y0,eave], [x1,y0,eave], [x1,y1,eave], [x0,y1,eave],
     along_x ? [x0+half,ym,ridge] : [xm,y0+half,ridge],
     along_x ? [x1-half,ym,ridge] : [xm,y1-half,ridge]];

module hip_roof() {
    cap = hip_cap_points();
    sw = cap[0]; se = cap[1]; ne = cap[2]; nw = cap[3];
    r0 = cap[4]; r1 = cap[5];
    width = se.x-sw.x;
    length = nw.y-sw.y;
    square_plan = abs(width-length) < 0.001;
    along_x = width > length;
    if (square_plan)
        for (edge = [[sw,se], [se,ne], [ne,nw], [nw,sw]])
            roof_panel(concat(edge, [(r0+r1)/2]), roof_thickness);
    else if (along_x) {
        roof_panel([sw,se,r1,r0], roof_thickness);
        roof_panel([se,ne,r1], roof_thickness);
        roof_panel([ne,nw,r0,r1], roof_thickness);
        roof_panel([nw,sw,r0], roof_thickness);
    } else {
        roof_panel([sw,se,r0], roof_thickness);
        roof_panel([se,ne,r1,r0], roof_thickness);
        roof_panel([ne,nw,r1], roof_thickness);
        roof_panel([nw,sw,r0,r1], roof_thickness);
    }
}

module roof_ring(x0, x1, y0, y1, width, height) {
    translate([x0-width, y0-width, flat_roof_top()])
        difference() {
            cube([x1-x0+2*width, y1-y0+2*width, height]);
            translate([width,width,-cut_overlap]) cube([x1-x0,y1-y0,height+2*cut_overlap]);
        }
}

module garage_roofs(id) {
    west = roof_west(); east = roof_east(); south = roof_south();
    north = roof_north(); clerestory = roof_clerestory();
    apex = [east,0,solar_soffit(0)];
    sw = [east,south,solar_soffit(south)];
    se = [lean_low.x,south,solar_soffit(south)];
    ne = [lean_low.x,0,lean_low.y];
    if (id == "" || id == "solar-roof")
        roof_panel([for (v = plan_corners(west,east,south,clerestory)) [v.x,v.y,solar_soffit(v.y)]], roof_thickness);
    if (id == "" || id == "metal-roofs") {
        hip_roof();
        roof_panel([for (v = plan_corners(lean_high.x,lean_low.x,0,north)) [v.x,v.y,lean_soffit(v.x)]], lean_thickness);
    }
    if (id == "" || id == "roof-trim") {
        roof_ring(west,east,clerestory-post_half,north,soffit_overhang,soffit_thickness);
        if (is_undef(steel_fascia))
            roof_ring(west-soffit_overhang,east+soffit_overhang,clerestory-post_half-soffit_overhang,
                      north+soffit_overhang,fascia_thickness,fascia_depth);
    }
    if (id == "" || id == "skylight") {
        roof_panel([apex,sw,se], skylight_thickness);
        roof_panel([apex,se,ne], skylight_thickness);
    }
    if (id == "" || id == "skylight-hip") {
        along = (se-apex)/norm(se-apex);
        up = cross(along, cross([0,0,1],along)/norm(cross([0,0,1],along)));
        straight_member(apex-1.5*up,se-1.5*up,"HSS",3,3,0,0);
    }
}
