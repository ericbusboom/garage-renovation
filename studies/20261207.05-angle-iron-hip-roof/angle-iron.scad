// Geometry study, in inches. The L profiles are for display only.
part = "cross-trusses";
piece = "";
chord_leg = is_undef(study_chord_leg) ? 2 : study_chord_leg;
web_leg = is_undef(study_web_leg) ? 1.5 : study_web_leg;
ridge_leg = is_undef(study_ridge_leg) ? chord_leg : study_ridge_leg;
secondary_members = is_undef(study_secondary) ? [] : study_secondary;
cap = hip_cap_points();
south = member_start("CT.top").y;
north = member_start("R-W4").y;
west = member_start("W.top").x;
east = member_start("E.top").x;
bottom_z = flat_roof_top() + 1;
skin_gap = [0, 0, 1.5];
west_peak = cap[4] - skin_gap;
east_peak = cap[5] - skin_gap;

function lower(p) = [p.x, p.y, bottom_z];
function interpolate(a, b, t) = a + (b-a)*t;
lower_ridge = [lower(west_peak),lower(east_peak)];

// The support lines are inset from the cap eaves by the same distance on all sides.
inset = west-cap[0].x;
slope = hip_rise/(cap[3].y-cap[0].y)*2;
heel_z = cap[0].z + inset*slope - skin_gap.z;

function eave(x, y) = [x, y, heel_z];

module angle(a, b, leg = 2, thickness = 0.1875) {
    along = (b-a)/norm(b-a);
    ref = abs(along.z) > 0.98 ? [1,0,0] : [0,0,1];
    side = cross(ref,along)/norm(cross(ref,along));
    up = cross(along,side);
    corner = -leg/2;
    start = a - 0.08*along;
    multmatrix([[side.x,up.x,along.x,start.x],
                [side.y,up.y,along.y,start.y],
                [side.z,up.z,along.z,start.z]])
        linear_extrude(height=norm(b-a)+0.16)
            translate([corner,corner])
                polygon([[0,0],[leg,0],[leg,thickness],
                         [thickness,thickness],[thickness,leg],[0,leg]]);
}

function cross_truss(peak) =
    let(s = eave(peak.x,south), n = eave(peak.x,north),
        top = [s, (s+peak)/2, peak, (peak+n)/2, n],
        base = [for (p = top) lower(p)])
    concat([["top",s,peak], ["top",peak,n], ["bottom",base[0],base[4]]],
           [for (i = [0,2,4]) ["web",base[i],top[i]]],
           [for (i = [1,3]) ["web",base[2],top[i]]],
           [["web",base[0],top[1]], ["web",base[4],top[3]]]);

// The cross truss supplies the shared vertical at the ridge end.
function hip_truss(heel, peak) =
    let(top = [for (i = [0:3]) interpolate(heel,peak,i/3)],
        base = [for (p = top) lower(p)])
    concat([["top",heel,peak], ["bottom",base[0],base[3]]],
           [for (i = [0:2]) each [["web",base[i],top[i]], ["web",base[i],top[i+1]]]]);

cross_trusses = [for (peak = [west_peak,east_peak]) cross_truss(peak)];
hip_heels = [eave(west,south),eave(east,south),eave(east,north),eave(west,north)];
hip_trusses = [for (i = [0:3]) hip_truss(hip_heels[i], i==0 || i==3 ? west_peak : east_peak)];

module draw_trusses(trusses) {
    for (i = [0:len(trusses)-1], j = [0:len(trusses[i])-1])
        if (piece == "" || piece == str(i,"/",j)) {
            member = trusses[i][j];
            angle(member[1],member[2],member[0]=="web" ? web_leg : chord_leg);
        }
}

module bearing(p, steel_z) {
    // Seats are schematic where the retained eave steel has differing top levels.
    translate([p.x-1.25,p.y-1.25,steel_z])
        cube([2.5,2.5,bottom_z-steel_z]);
}

assert(west_peak.x < east_peak.x && west_peak.y == east_peak.y,
       "The angle study requires a west-east ridge");
assert(abs(inset-(south-cap[0].y)) < 0.001
       && abs(inset-(cap[1].x-east)) < 0.001
       && abs(inset-(cap[3].y-north)) < 0.001,
       "The four bearing lines must be equally inset from the eaves");

scale(25.4) {
    if (part == "cross-trusses") draw_trusses(cross_trusses);
    if (part == "hip-trusses") draw_trusses(hip_trusses);
    if (part == "ridge") angle(west_peak,east_peak,ridge_leg);
    if (part == "ridge-tie") angle(lower_ridge[0],lower_ridge[1],chord_leg);
    if (part == "panel-supports" || part == "plane-braces")
        if (len(secondary_members))
            for (i = [0:len(secondary_members)-1]) {
                member = secondary_members[i];
                if (member[0] == part && (piece == "" || piece == str(i))) {
                    family = len(member)>5 ? member[5] : "HSS";
                    straight_member(member[1],member[2],family,member[3],member[4],0.0566,0.5);
                }
            }
    if (part == "bearings") {
        for (peak = [west_peak,east_peak]) {
            bearing(eave(peak.x,south),steel_top("CT.top"));
            bearing(eave(peak.x,north),steel_top("R-W4"));
        }
        for (y = [south,north]) {
            bearing(eave(west,y),steel_top("W.top"));
            bearing(eave(east,y),steel_top("E.top"));
        }
    }
    if (part == "skin") hip_roof();
    if (part == "lean-to")
        roof_panel([for (v = plan_corners(lean_high.x,lean_low.x,0,roof_north()))
            [v.x,v.y,lean_soffit(v.x)]], lean_thickness);
}

if (part == "layout")
    echo([cap, cross_trusses, hip_trusses, bottom_z, lower_ridge]);
