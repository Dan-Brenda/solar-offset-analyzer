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


ORANGE = "#eb6834"
GREEN = "#1baf7a"
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def frame(title, subtitle, label, top, step, height=520):
    """Start a chart: title, dollar grid lines, and a function for heights."""
    bottom = height - 80
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height}" '
        f'font-family="Segoe UI, Helvetica, Arial, sans-serif" role="img" aria-label="{label}">',
        f'<rect width="{WIDTH}" height="{height}" fill="{PAPER}"/>',
        text(24, 38, title, 22, more='font-weight="600"'),
        text(24, 64, subtitle, 14, MUTED),
    ]

    def y(dollars):
        return bottom - (bottom - 130) * dollars / top

    for dollars in range(0, top + 1, step):
        parts.append(
            f'<line x1="70" y1="{y(dollars):.1f}" x2="{RIGHT}" y2="{y(dollars):.1f}" stroke="{GRID}"/>'
        )
        parts.append(text(60, y(dollars) + 5, f"${dollars:,}", 13, MUTED, "end"))
    return parts, y


def legend(items):
    """Color keys in a row under the subtitle."""
    parts, x = [], 24
    for color, words in items:
        parts.append(f'<rect x="{x}" y="84" width="14" height="14" rx="3" fill="{color}"/>')
        parts.append(text(x + 20, 96, words, 14))
        x += 44 + 8 * len(words)
    return parts


def bar(x, y_top, y_bottom, width, color):
    height = max(y_bottom - y_top, 0)
    return (
        f'<rect x="{x:.1f}" y="{y_top:.1f}" width="{width:.1f}" '
        f'height="{height:.1f}" rx="2" fill="{color}"/>'
    )


def sizing_svg(table, limit_kw):
    """What each added kW saves, with and without a battery."""
    parts, y = frame(
        "Without a battery, each added kW saves less than the last",
        "Extra yearly savings from the last kW added, sample home. "
        "The battery line starts to fall after 3 kW.",
        "Line chart of savings per added kW by system size.",
        1000, 200,
    )

    def x(kw):
        return 110 + 65 * (kw - 1)

    parts.append(
        f'<rect x="{x(limit_kw):.1f}" y="130" width="{RIGHT - x(limit_kw):.1f}" '
        f'height="{y(0) - 130:.1f}" fill="#f2f2f2"/>'
    )
    for line, words in enumerate(["Above the", "size limit for", "this home"]):
        parts.append(text(RIGHT - 6, 150 + 17 * line, words, 13, MUTED, "end"))
    parts += legend([(BLUE, "Solar only"), (ORANGE, "Solar with a battery")])
    for battery, color in [(False, BLUE), (True, ORANGE)]:
        rows = table[table["battery"] == battery]
        points = [(x(r.size_kw), y(r.last_kw_saves)) for r in rows.itertuples()]
        path = " ".join(f"{a:.1f},{b:.1f}" for a, b in points)
        parts.append(f'<polyline points="{path}" fill="none" stroke="{color}" stroke-width="2"/>')
        for a, b in points:
            parts.append(
                f'<circle cx="{a:.1f}" cy="{b:.1f}" r="4.5" fill="{color}" stroke="{PAPER}" stroke-width="2"/>'
            )
        for row in rows[rows["size_kw"].isin([3, 5])].itertuples():
            parts.append(
                text(x(row.size_kw) + 8, y(row.last_kw_saves) - 10, f"${row.last_kw_saves:,.0f}", 13)
            )
    for kw in table["size_kw"].unique():
        parts.append(text(x(kw), y(0) + 22, f"{kw}", 13, MUTED, "middle"))
    parts.append(text(400, y(0) + 48, "System size in kW", 14, INK, "middle"))
    return "\n".join(parts + ["</svg>"]) + "\n"


def battery_svg(months):
    """Monthly bills with solar, with and without the battery."""
    parts, y = frame(
        "The battery saves the most in summer and early fall",
        "Monthly bill with 5 kW of solar, sample home, 2026 prices.",
        "Bar chart of monthly bills with and without a battery.",
        600, 100,
    )
    parts += legend([(BLUE, "Solar only"), (ORANGE, "Solar with a battery")])
    for row in months.itertuples():
        x = 82 + 54 * (row.month - 1)
        parts.append(bar(x, y(row.solar_only), y(0), 20, BLUE))
        parts.append(bar(x + 22, y(row.with_battery), y(0), 20, ORANGE))
        parts.append(text(x + 21, y(0) + 22, MONTHS[row.month - 1], 13, MUTED, "middle"))
    return "\n".join(parts + ["</svg>"]) + "\n"


def timing_svg(hours):
    """Yearly solar savings by hour of the day."""
    made, saved = hours["made"].sum(), (hours["home_value"] + hours["export_value"]).sum()

    def shares(start, end):
        part = hours[hours["hour"].between(start, end - 1)]
        value = (part["home_value"] + part["export_value"]).sum()
        return [
            f"{part['made'].sum() / made:.0%} of the solar",
            f"{value / saved:.0%} of the savings",
        ]

    parts, y = frame(
        "Late afternoon solar is worth the most",
        "Yearly savings by the hour the solar was made. 5 kW, no battery, sample home.",
        "Stacked bar chart of yearly solar savings by hour of the day.",
        420, 100,
    )
    parts += legend([(BLUE, "Used at home"), (GREEN, "Exported")])
    for row in hours[hours["hour"].between(6, 19)].itertuples():
        x = 84 + 46 * (row.hour - 6)
        top = y(row.home_value)
        parts.append(bar(x, top, y(0), 34, BLUE))
        if row.export_value >= 1:
            parts.append(bar(x, y(row.home_value + row.export_value) - 2, top - 2, 34, GREEN))
        clock = f"{(row.hour - 1) % 12 + 1} {'am' if row.hour < 12 else 'pm'}"
        parts.append(text(x + 17, y(0) + 22, clock, 13, MUTED, "middle"))
    for start, end, words in [(10, 14, "10 a.m. to 2 p.m."), (14, 18, "2 to 6 p.m.")]:
        left, right = 84 + 46 * (start - 6), 84 + 46 * (end - 6) - 12
        line_y = y(150) if start == 10 else y(340)
        parts.append(
            f'<line x1="{left}" y1="{line_y:.1f}" x2="{right}" y2="{line_y:.1f}" stroke="{MUTED}"/>'
        )
        middle = (left + right) / 2
        parts.append(text(middle, line_y - 43, words, 13, INK, "middle", 'font-weight="600"'))
        for line, share in enumerate(shares(start, end)):
            parts.append(text(middle, line_y - 26 + 17 * line, share, 13, INK, "middle"))
    parts.append(text(400, y(0) + 48, "Hour the solar was made", 14, INK, "middle"))
    return "\n".join(parts + ["</svg>"]) + "\n"
