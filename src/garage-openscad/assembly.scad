// The generated assembly can be opened in OpenSCAD. Exported units are mm.
part = "all"; // [all, frame, walls, doors, glazing]
piece = ""; // Optional member ID or wall code

scale(25.4) {
    if (part == "all" || part == "frame")
        color("Gainsboro") garage_frame(piece);
    if (part == "all" || part == "walls")
        color("Silver") garage_walls("walls", piece);
    if (part == "all" || part == "doors")
        color("SteelBlue") garage_walls("doors", piece);
    if (part == "all" || part == "glazing")
        color("LightBlue", 0.4) garage_walls("glazing", piece);
}
