// The generated assembly can be opened in OpenSCAD. Exported units are mm.
part = "all"; // [all, frame, walls, doors, glazing, roof, floors, layout, mural, catalogue]
piece = ""; // Optional component name, frame member ID, or wall code.

if (part == "catalogue") {
    layout_parts("", catalogue=true);
} else scale(25.4) {
    if (part == "all" || part == "frame")
        color("Gainsboro") garage_frame(piece);
    if (part == "all" || part == "walls")
        color("Silver") garage_walls("walls", piece);
    if (part == "all" || part == "doors")
        color("SteelBlue") garage_walls("doors", piece);
    if (part == "all" || part == "glazing")
        color("LightBlue", 0.4) garage_walls("glazing", piece);
    if (part == "all" || part == "roof") garage_roofs(piece);
    if (part == "all" || part == "floors") garage_floors(piece);
    if (part == "all" || part == "layout") layout_parts(piece);
    if (part == "all" || part == "mural") stair_mural();
}
