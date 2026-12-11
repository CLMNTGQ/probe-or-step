"""Draw the observed development frontier for the frozen reversal scenario."""
import argparse
import csv
import json
from pathlib import Path


def plot(table, selection):
    scenario = next(row for row in selection["scenarios"] if row["regime"] == "trace reversal")
    _, radius, tolerance, _ = scenario["goal"]
    rows = {}
    for row in table:
        heading, r, t, deadline = json.loads(row["goal"])
        if (r, t, int(row["prior_id"])) == (radius, tolerance, scenario["prior_id"]):
            rows[heading, deadline] = row
    headings = sorted({heading for heading, _ in rows})
    deadlines = sorted({deadline for _, deadline in rows}, reverse=True)
    selected = scenario["goal"][0], scenario["goal"][3]
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="910" height="315" viewBox="0 0 910 315">',
           '<title>Development decision frontier for walking versus roll</title>',
           '<rect width="100%" height="100%" fill="#fff"/>',
           '<g font-family="sans-serif" fill="#26323b" font-size="12">']

    def label(x, y, caption, anchor="start", size=12):
        svg.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}">{caption}</text>')

    label(20, 26, "Where does the preferred first movement change?", size=19)
    label(20, 49, f"Development starts · {radius * 100:g} cm position tolerance · ±{tolerance}° heading tolerance")
    for left, key, title in ((112, "observed_reduced", "Post-movement pose"),
                             (520, "observed_full", "Pose and transient trace")):
        label(left, 79, title, size=15)
        for i, deadline in enumerate(deadlines):
            y = 92 + 28 * i
            label(left - 12, y + 18, f"{deadline / 50:.1f} s", "end")
            for j, heading in enumerate(headings):
                x = left + 27 * j
                value = float(rows[heading, deadline][key])
                color = "#d27937" if value > 0 else "#416b87" if value < 0 else "#dedede"
                svg.append(f'<rect x="{x}" y="{y}" width="25" height="26" fill="{color}">')
                svg.append(f'<title>{heading}°, {deadline / 50:.1f} s, roll gain {100*value:+.1f} pp</title></rect>')
                if (heading, deadline) == selected:
                    svg.append(f'<rect x="{x+2}" y="{y+2}" width="21" height="22" fill="none" stroke="#151515" stroke-width="2"/>')
                if i == len(deadlines) - 1 and heading % 10 == 0:
                    label(x + 12, y + 46, f"{heading}°", "middle")
        label(left + 167, 251, "Target heading", "middle")
    for x, color, caption in ((113, "#416b87", "Walk favored"),
                              (263, "#d27937", "Roll favored"),
                              (411, "#dedede", "Tie"),
                              (493, "none", "Frozen scenario for independent evaluation")):
        svg.append(f'<rect x="{x}" y="270" width="13" height="13" fill="{color}" stroke="#26323b"/>')
        label(x + 20, 281, caption)
    svg.append("</g></svg>")
    return "\n".join(svg) + "\n"


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for arg in ("frontier", "selection", "output"):
        cli.add_argument(arg, type=Path)
    args = cli.parse_args()
    with args.frontier.open() as file:
        args.output.write_text(plot(csv.DictReader(file), json.loads(args.selection.read_text())))
