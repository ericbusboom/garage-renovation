// Geometry for the accepted utility layout. The scenario data are in inches.
part = "layout";
piece = "";

module worktop() {
    difference() {
        union() {
            translate(east_origin) cube(east_size);
            translate(return_origin) cube(return_size);
        }
        translate(sink_origin - [0.01, 0.01, 0.01]) cube(sink_size + [0.02, 0.02, 0.02]);
    }
}

module sink_basin() {
    difference() {
        translate(sink_origin) cube(sink_size);
        translate(sink_origin + [0.5, 0.5, 0.75])
            cube([sink_size.x - 1, sink_size.y - 1, sink_size.z]);
    }
}

module server_case() {
    // Local negative Y faces the aisle after rotation. The case is open there.
    translate(server_center) rotate([0, 0, server_angle - 180])
        translate([-server_size.x/2, -server_size.y/2, 0])
            difference() {
                cube(server_size);
                translate([0.5, -0.01, 0.5]) cube(server_size - [1, 0.49, 1]);
            }
}

scale(25.4) {
    if (piece == "counter") worktop();
    if (piece == "sink") sink_basin();
    if (piece == "heater") translate(heater_center) cylinder(d=heater_diameter, h=heater_height, $fn=36);
    if (piece == "server") server_case();
    if (piece == "panel") translate(panel_origin) cube(panel_size);
    if (piece == "powerwall") translate(powerwall_origin) cube(powerwall_size);
}
