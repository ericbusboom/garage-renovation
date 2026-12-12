// West wall post. SW floor datum, inch inputs, millimetre output.
// The generator supplies axis, bearing, width and wall. No foundation
// dimensions are selected. A null embedment clips the model at the floor.
embedment = undef;
part = "post";
piece = "";
$fn = 32;
module profile(w, r) {
    offset(r=r) square([w-2*r,w-2*r], center=true);
}
module tube() {
    difference() {
        profile(width, 2*wall);
        profile(width-2*wall, wall);
    }
}
below = is_undef(embedment) ? 0 : embedment;
assert(below >= 0);
scale(25.4) translate([axis[0], axis[1], -below])
    linear_extrude(height=bearing+below) tube();
