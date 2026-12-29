"""Audit the two actual bits, using only existing controlled guide records."""
from argparse import ArgumentParser
import csv
from math import erfc, sqrt
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent
DATA = ROOT.parent / "active_test" / "results"
SIGMA_MM = 1.5
SAMPLES = {40: "early_mm", 100: "late_mm", 200: "x200_12"}


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def motions():
    # Nominal stiffness only. Retain one row per physical trajectory, regardless of goal.
    table = {}
    for r in read(DATA / "motions.csv"):
        if int(r["k"]) == 200:
            key = r["link"], float(r["kg"]), float(r["launch"]), int(r["world"])
            if key in table:
                raise ValueError("Nonunique setting")
            table[key] = r
    if len(table) != 180:
        raise ValueError("Expected 90 paired launches")
    return table


def error(gap):
    """Equal-prior error of the midpoint bit under the stipulated Gaussian noise."""
    return 0.5 * erfc(abs(gap)/(2*sqrt(2)*SIGMA_MM))


def audit(data):
    for ms in (40, 100):
        for speed in sorted({k[2] for k in data}):
            col = SAMPLES[ms]
            gaps = [abs(float(r[col])-float(data[link,m,v,1][col]))
                    for (link,m,v,b),r in data.items() if b == 0 and v == speed]
            if len(gaps) != 15:
                raise ValueError("Missing or repeated launches")
            yield dict(ms=ms, launch_m_s=speed, pairs=len(gaps),
                       distinct=sum(g>0 for g in gaps), max_gap_mm=max(gaps),
                       mean_bit_error=mean(map(error,gaps)), min_bit_error=error(max(gaps)),
                       max_bit_error=error(min(gaps)))


def check_native(data, root):
    """Optional offline comparison. Never give either bit access to the 200 ms outcome."""
    keys = set()
    diff = {ms: [] for ms in SAMPLES}
    for path in (root/"fixtures"/"results", root/"mode_test"/"results"):
        samples = {(r["id"],int(r["ms"])):float(r["h125_mm"])
                   for r in read(path/"samples.csv")}
        for r in read(path/"cases.csv"):
            if [float(r[k]) for k in ("mass_kg","k_N_m","tau_s")] != [1,200,.16]:
                continue
            if "level" in r:
                if int(r["level"]) not in (1,2):
                    continue
                link, world = "unlinked", int(r["level"])-1
            else:
                link = r["mode"] if r["mode"]=="locked" else "mobile"+r["ky_N_m"]
                world = int(r["threshold"])
            key = link,1.,float(r["speed_m_s"]),world
            if key in keys:
                raise ValueError("Duplicate comparison")
            keys.add(key)
            for ms, col in SAMPLES.items():
                diff[ms].append(abs(samples[r["id"],ms]-float(data[key][col])))
    if len(keys) != 50 or max(map(max,diff.values())) >= .001:
        raise ValueError("Check guide overlap or clock")
    return {ms:max(values) for ms,values in diff.items()}


def save(path):
    rows = list(audit(motions()))
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    p = ArgumentParser()
    p.add_argument("out", type=Path)
    p.add_argument("--native", type=Path)
    args = p.parse_args()
    save(args.out)
    if args.native:
        print("Maximum errors in mm by time in ms", check_native(motions(),args.native))
