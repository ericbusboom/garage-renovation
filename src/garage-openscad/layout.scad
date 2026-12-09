// Editable layout from the working garage layout, in inches.
// Each row carries name, color, opacity, southwest-bottom point, and XYZ size.
// The last field selects a cylindrical envelope for tanks and the compressor.
function loft_floor() = steel_top("B-1") + loft_deck_thickness;
rear_door_layout = !is_undef(north_door_trial);
// Retain Cabinet 5's rear edge at Y=257 and clear the face of W3 at X=-31.5.
shelving_s3_origin = rear_door_layout ? [-31, 167, loft_floor()] : [112.75, 176, loft_floor()];

walkways = [
    ["walkway T1", "#c7b995", 1.0, [-32.0, 128.0, loft_floor()], [35.75, 36.0, 0.25], false],
    ["walkway T2", "#c7b995", 1.0, [3.75, 128.0, loft_floor()], [36.0, 36.0, 0.25], false],
    ["walkway T3", "#c7b995", 1.0, [3.75, 95.0, loft_floor()], [36.0, 33.0, 0.25], false],
    ["walkway T4", "#c7b995", 1.0, [39.75, 95.0, loft_floor()], [36.0, 33.0, 0.25], false],
    ["walkway T5", "#c7b995", 1.0, [75.75, 95.0, loft_floor()], [36.0, 33.0, 0.25], false],
    ["walkway T6", "#c7b995", 1.0, [111.75, 95.0, loft_floor()], [36.0, 33.0, 0.25], false],
    ["walkway T7", "#c7b995", 1.0, [147.75, 95.0, loft_floor()], [36.0, 33.0, 0.25], false],
    ["walkway T8", "#c7b995", 1.0, [39.75, 128.0, loft_floor()], [36.0, 33.0, 0.25], false],
    ["walkway T9", "#c7b995", 1.0, [39.75, 161.0, loft_floor()], [36.0, 33.0, 0.25], false],
    ["walkway T11", "#c7b995", 1.0, [147.75, 128.0, loft_floor()], [36.0, 34.5, 0.25], false],
    ["walkway T12", "#c7b995", 1.0, [147.75, 162.5, loft_floor()], [36.0, 34.5, 0.25], false],
    ["walkway T13", "#c7b995", 1.0, [147.75, 197.0, loft_floor()], [36.0, 34.5, 0.25], false],
    ["walkway T14", "#c7b995", 1.0, [147.75, 231.5, loft_floor()], [36.0, 34.5, 0.25], false],
    ["walkway T15", "#c7b995", 1.0, [16.75, 194.0, loft_floor()], [36.0, 36.0, 0.25], false],
    ["walkway T16", "#c7b995", 1.0, [52.75, 194.0, loft_floor()], [36.0, 36.0, 0.25], false],
    ["walkway T17", "#c7b995", 1.0, [16.75, 230.0, loft_floor()], [36.0, 36.0, 0.25], false],
    ["walkway T18", "#c7b995", 1.0, [52.75, 230.0, loft_floor()], [36.0, 36.0, 0.25], false]
];

cabinets = [
    ["GF-C1 lower", "#d6d8da", 0.95, [211.5, 56.5, 0.0], [30.0, 48.0, 40.0], false],
    ["GF-C1 upper", "#d6d8da", 0.95, [211.5, 56.5, 60.0], [30.0, 48.0, 38.5], false],
    ["GF-C2 lower", "#d6d8da", 0.95, [211.5, 105.5, 0.0], [30.0, 48.0, 40.0], false],
    ["GF-C2 upper", "#d6d8da", 0.95, [211.5, 105.5, 60.0], [30.0, 48.0, 38.5], false],
    ["GF-C3 lower", "#d6d8da", 0.95, [211.5, 154.5, 0.0], [30.0, 48.0, 40.0], false],
    ["GF-C3 upper", "#d6d8da", 0.95, [211.5, 154.5, 60.0], [30.0, 48.0, 38.5], false],
    ["LC laundry cabinet", "#c8cdd1", 0.72, [149.5, 5.0, 0.0], [58.0, 30.0, 66.0], false],
    ["LC appliance bay 1", "#8fa5b3", 1.0, [151.0, 34.5, 1.5], [26.75, 0.5, 37.5], false],
    ["LC appliance bay 2", "#8fa5b3", 1.0, [179.25, 34.5, 1.5], [26.75, 0.5, 37.5], false],
    ["CHEST", "#b23a32", 0.95, [-31.5, 187.5, 0.0], [18.0, 26.0, 58.0], false],
    ["HUSKY", "#e0782a", 0.95, [7.5, 35.0, 0.0], [25.0, 46.0, 36.0], false],
    ["D1", "#c9a87c", 0.95, [7.5, 151.0, 0.0], [36.0, 24.0, 72.0], false],
    ["cabinet 1", "#d6d8da", 1.0, [137.5, 71.0, loft_floor()], [48.0, 24.0, 72.0], false],
    ["cabinet 2", "#d6d8da", 1.0, [89.5, 71.0, loft_floor()], [48.0, 24.0, 72.0], false],
    if (!rear_door_layout)
        ["cabinet 5", "#d6d8da", 1.0, [-32.0, 209.0, loft_floor()], [24.0, 48.0, 64.0], false],
    ["crate B1", "#b8956a", 1.0, [183.5, 21.0, loft_floor()], [26.0, 50.0, 46.0], false],
    ["shelving S1", "#9ca3aa", 1.0, [185.5, 86.0, loft_floor()], [24.0, 90.0, 90.0], false],
    ["shelving S2", "#9ca3aa", 1.0, [185.5, 176.0, loft_floor()], [24.0, 90.0, 90.0], false],
    ["shelving S3", "#9ca3aa", 1.0, shelving_s3_origin, [24.0, 90.0, 90.0], false]
];

workbenches = [
    ["D1-T", "#8a6f4d", 0.95, [19.5, 138.0, 36.0], [16.0, 50.0, 4.0], false],
    ["WOOD", "#b98a55", 0.95, [67.5, 77.0, 0.0], [60.0, 36.0, 36.0], false],
    ["METAL", "#8e979e", 0.95, [127.5, 77.0, 0.0], [48.0, 36.0, 36.0], false],
    ["SIDE", "#b98a55", 0.95, [146.5, 233.5, 0.0], [26.0, 32.0, 38.0], false],
    ["B-S · south-wall bench base", "#aeb4b8", 0.38, [7.5, 5.0, 0.0], [102.0, 30.0, 36.0], false],
    ["B-S · south-wall bench top", "#a46f3e", 0.98, [7.5, 5.0, 36.0], [102.0, 30.0, 1.5], false]
];

equipment = [
    ["SAW", "#6d7f8c", 0.95, [143.5, 156.5, 0.0], [32.0, 77.0, 38.0], false],
    ["LATHE envelope", "#657783", 0.82, [7.5, 81.0, 0.0], [24.0, 57.0, 48.0], false],
    ["TORMACH 440 envelope", "#5f8f7e", 1.0, [-29.5, 217.5, 0.0], [36.0, 46.0, 72.0], false],
    ["TORMACH console", "#d9b36a", 0.95, [8.5, 261.5, 48.0], [16.0, 4.0, 12.0], false],
    ["north wall EP-N", "#b9c4cc", 1.0, [221.5, 260.5, 48.0], [16.0, 5.0, 30.0], false],
    ["shed PW", "#eceff1", 1.0, [234.9, -58.0, 12.0], [7.6, 24.0, 43.5], false],
    ["shed EP", "#b9c4cc", 1.0, [188.0, -5.0, 48.0], [16.0, 5.0, 30.0], false],
    ["shed RACK", "#3f4852", 1.0, [208.0, -14.0, 54.0], [22.0, 14.0, 24.0], false],
    ["shed WH", "#e7e9eb", 1.0, [222.5, -20.0, 0.0], [20.0, 20.0, 29.0], true],
    ["machine M1", "#c9a87c", 1.0, [99.5, 23.0, loft_floor()], [24.0, 48.0, 40.0], false],
    ["machine M2", "#c9a87c", 1.0, [123.5, 23.0, loft_floor()], [24.0, 48.0, 40.0], false],
    ["compressor C1", "#5b6a78", 1.0, [147.5, 29.0, loft_floor()], [18.0, 18.0, 36.0], true],
    ["machine DC", "#c9a87c", 1.0, [147.5, 47.0, loft_floor()], [36.0, 24.0, 60.0], false],
    ["machine CNC", "#c9a87c", 1.0, [3.75, 12.0, loft_floor()], [60.0, 46.0, 37.0], false],
    ["machine CNCg", "#c9a87c", 1.0, [3.75, 58.0, loft_floor()], [60.0, 13.0, 53.25], false]
];

clearances = [
    ["TORMACH operator zone", "#bfe3d4", 0.7, [6.5, 217.5, 0.0], [36.0, 46.0, 0.3], false]
];

base_layout_groups = [
    ["walkways", walkways], ["cabinets", cabinets], ["workbenches", workbenches],
    ["equipment", equipment], ["clearances", clearances]
];

selected_shed_items = revised_shed ? southeast_items : [];
layout_groups = [for (group = base_layout_groups)
    [group[0], concat(
        [for (row = group[1]) if (!len([for (item = selected_shed_items) if (row[0] == item[0]) 1])) row],
        [for (item = selected_shed_items) if (item[1] == group[0])
            [item[0], item[2], item[3], item[4], item[5], item[6]]]
    )]];

module sink_bench(row) {
    sink = selected_shed_items[search(["shed sink"], selected_shed_items)[0]];
    position = sink[4] - row[3];
    difference() {
        cube(row[4]);
        translate([position.x + 0.5, position.y + 0.5, -cut_overlap])
            cube([sink[5].x - 1, sink[5].y - 1, row[4].z + 2*cut_overlap]);
    }
}

module layout_parts(id, catalogue=false) {
    for (group = layout_groups, row = group[1])
        if (catalogue)
            echo([row[0], group[0], row[2], row[1]]);
        else if (id == "" || id == row[0])
            color(row[1], row[2]) translate(row[3])
                if (row[5])
                    translate([row[4].x/2,row[4].y/2,0])
                        scale([row[4].x,row[4].y,1]) cylinder(h=row[4].z, d=1, $fn=36);
                else if (row[0] == "shed sink bench") sink_bench(row);
                else if (row[0] == "shed sink")
                    difference() {
                        cube(row[4]);
                        translate([0.5, 0.5, 0.75])
                            cube([row[4].x-1, row[4].y-1, row[4].z]);
                    }
                else cube(row[4]);
}

module garage_floors(id) {
    west = member_start("BW").x;
    east = member_start("BE").x;
    north = member_start("B-N").y;
    west_extension = member_start("W3").y;
    shed_west = shed_west_edge();
    shed_east = max(member_start("S1").x, member_start("E-S2").x);
    shed_south = member_start("S1").y;
    if (id == "" || id == "loft-floor")
        for (deck = frame_decks)
            let(x = deck[1], y = deck[2], width = min(x[1],east)-x[0])
            if (width >= 1)
                translate([x[0],y[0],steel_top("B-1")]) cube([width,y[1]-y[0],loft_deck_thickness]);
    if (id == "" || id == "floor-extensions") {
        translate([west,west_extension,-0.3]) cube([-west,north-west_extension,0.3]);
        translate([0,existing_length,-0.3]) cube([east,north-existing_length,0.3]);
    }
    if (id == "" || id == "shed-pad")
        translate([shed_west,shed_south,-4]) cube([shed_east-shed_west,-shed_south,4]);
}
