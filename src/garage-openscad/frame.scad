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

function fascia_member_ids() = ["CT.top", "E.top", "R-W4", "W.top"];

module frame_member_solid(row) {
    if (len(row[8]))
        bevelled_rafter(row[8][0], row[8][1], row[4]);
    else
        straight_member(row[1], row[2], row[3], row[4], row[5], row[6], row[7]);
}

module mitered_fascia(row) {
    corners = [for (name = fascia_member_ids()) each [member_start(name), member_end(name)]];
    x0 = min([for (p = corners) p.x]);
    x1 = max([for (p = corners) p.x]);
    y0 = min([for (p = corners) p.y]);
    y1 = max([for (p = corners) p.y]);
    w = row[4]/2;
    sw = [x0-w,y0-w]; se = [x1+w,y0-w];
    nw = [x0-w,y1+w]; ne = [x1+w,y1+w];
    isw = [x0+w,y0+w]; ise = [x1-w,y0+w];
    inw = [x0+w,y1-w]; ine = [x1-w,y1-w];
    clip = row[0] == "CT.top" ? [sw,se,ise,isw] :
           row[0] == "E.top" ? [se,ne,ine,ise] :
           row[0] == "R-W4" ? [ine,ne,nw,inw] : [sw,isw,inw,nw];
    along = (row[2]-row[1])/norm(row[2]-row[1]);
    intersection() {
        straight_member(row[1]-w*along, row[2]+w*along,
                        row[3], row[4], row[5], row[6], row[7]);
        translate([0,0,steel_fascia[0]-row[5]-1])
            linear_extrude(height=row[5]+2) polygon(clip);
    }
}

module coped_fascia_girder(row) {
    fascia = frame_member("CT.top");
    y0 = min(row[1].y,row[2].y);
    y1 = max(row[1].y,row[2].y);
    x0 = row[1].x-row[4]/2-1;
    width = row[4]+2;
    top = steel_fascia[0];
    gap = 1/16;
    flange_clearance = fascia[4]/2+gap;
    web_clearance = fascia[7]/2+gap;
    clear_web_bottom = top-fascia[5]+fascia[6]+gap;
    clear_web_height = fascia[5]-2*(fascia[6]+gap);
    intersection() {
        frame_member_solid(row);
        union() {
            translate([x0,y0+flange_clearance,top-row[5]-1])
                cube([width,y1-y0-2*flange_clearance,row[5]+2]);
            translate([x0,y0+web_clearance,clear_web_bottom])
                cube([width,y1-y0-2*web_clearance,clear_web_height]);
        }
    }
}

module garage_frame(id="") {
    hidden = is_undef(frame_hidden) ? [] : frame_hidden;
    fascia_trial = is_undef(steel_fascia) ? false : len(steel_fascia) == 4;
    for (row = frame_members)
        if ((id == "" || row[0] == id) && !len([for (name = hidden) if (name == row[0]) name])) {
            if (fascia_trial && len([for (name = fascia_member_ids()) if (name == row[0]) name]))
                mitered_fascia(row);
            else if (fascia_trial && len([for (name = steel_fascia[3]) if (name == row[0]) name]))
                coped_fascia_girder(row);
            else if (fascia_trial && len([for (name = steel_fascia[2]) if (name == row[0]) name]))
                intersection() {
                    frame_member_solid(row);
                    x0 = min(row[1].x,row[2].x)-row[4]-row[5];
                    y0 = min(row[1].y,row[2].y)-row[4]-row[5];
                    z0 = min(row[1].z,row[2].z)-row[4]-row[5];
                    bearing = steel_fascia[0]-member_depth("CT.top");
                    translate([x0,y0,z0])
                        cube([max(row[1].x,row[2].x)-x0+row[4]+row[5],
                              max(row[1].y,row[2].y)-y0+row[4]+row[5],bearing-z0]);
                }
            else
                frame_member_solid(row);
        }
}
