"""Draw the many-homes chart as an SVG file, with no extra packages."""

BLUE, INK, MUTED, GRID, PAPER = "#257de0", "#191919", "#666666", "#e6e6e6", "#ffffff"
WIDTH, HEIGHT = 760, 640
LEFT, RIGHT, TOP, BOTTOM = 90, 730, 110, 560
TOP_DOLLARS = 5000


def x_at(dollars):
    return LEFT + (RIGHT - LEFT) * dollars / TOP_DOLLARS


def y_at(dollars):
    return BOTTOM - (BOTTOM - TOP) * dollars / TOP_DOLLARS


def text(x, y, words, size=14, color=INK, anchor="start", more=""):
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}" '
        f'text-anchor="{anchor}" {more}>{words}</text>'
    )


def many_homes_svg(homes):
    """One dot per home: the model's savings across, the shortcut's up."""
    if homes[["model_total", "shortcut"]].max().max() > TOP_DOLLARS:
        raise ValueError("a home does not fit on the chart")
    middle = (LEFT + RIGHT) / 2
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" '
        'font-family="Segoe UI, Helvetica, Arial, sans-serif" role="img" '
        'aria-label="Scatter chart. The shortcut gives every home about the same '
        'savings, while the hour-by-hour model gives very different savings.">',
        f'<rect width="{WIDTH}" height="{HEIGHT}" fill="{PAPER}"/>',
        text(24, 38, "The shortcut gives every home about the same answer", 22, more='font-weight="600"'),
        text(
            24, 64,
            f"Yearly savings from the same 5 kW solar system. Each dot is one of {len(homes)} "
            "modeled San Diego homes.",
            14, MUTED,
        ),
    ]
    for dollars in range(0, TOP_DOLLARS + 1, 1000):
        x, y = x_at(dollars), y_at(dollars)
        parts.append(f'<line x1="{LEFT}" y1="{y:.1f}" x2="{RIGHT}" y2="{y:.1f}" stroke="{GRID}"/>')
        parts.append(text(LEFT - 10, y + 5, f"${dollars:,}", 13, MUTED, "end"))
        parts.append(text(x, BOTTOM + 22, f"${dollars:,}", 13, MUTED, "middle"))
    parts.append(
        f'<line x1="{x_at(0):.1f}" y1="{y_at(0):.1f}" x2="{x_at(TOP_DOLLARS):.1f}" '
        f'y2="{y_at(TOP_DOLLARS):.1f}" stroke="{MUTED}" stroke-width="2"/>'
    )
    for home in homes.itertuples():
        parts.append(
            f'<circle cx="{x_at(home.model_total):.1f}" cy="{y_at(home.shortcut):.1f}" r="4.5" '
            f'fill="{BLUE}" stroke="{PAPER}" stroke-width="1"/>'
        )
    parts += [
        text(x_at(3900), y_at(4250), "If the shortcut were right,", 14, INK, "end"),
        text(x_at(3900), y_at(4060), "dots would follow this line", 14, INK, "end"),
        text(x_at(3000), y_at(1800), "Shortcut too low", 14, INK),
        text(x_at(1000), y_at(2560), "Shortcut too high", 14, INK),
        text(middle, BOTTOM + 52, "Drop in the yearly bill, from the hour-by-hour model", 14, INK, "middle"),
        text(
            26, (TOP + BOTTOM) / 2, "Yearly savings, from the average-bill shortcut", 14, INK, "middle",
            f'transform="rotate(-90 26 {(TOP + BOTTOM) / 2:.0f})"',
        ),
        "</svg>",
    ]
    return "\n".join(parts) + "\n"
