"""Post hoc replay of the two disjoint negative-pulse cases, including crossovers."""

import argparse
import os
from pathlib import Path

import numpy as np
from calibration_walk import Bench, approach, commands, hold, probes, scaled
from correction_score import ROOT, archive, checks, save
from correction_walk import outcome


def replay(folder):
    errors, _ = archive(ROOT)
    signed = checks(errors[32:, :, 3, :4, :4, 1]).all(-1)
    ids = np.flatnonzero(signed.any((2, 3)).all(1) & ~signed.all(1).any((1, 2)))
    np.testing.assert_array_equal(ids, [8, 20])
    b = Bench(Path(os.environ["RL"]).resolve(), Path(os.environ["WALK"]).resolve())
    rows = []
    for i in ids:
        for selected in (0, 1):
            # Report the first successful plan for each world in original command order.
            u, v = np.argwhere(signed[i, selected])[0]
            for w, g in enumerate((0.6, 1.4)):
                origin, yaw, pre, _ = approach(b, 32 + int(i))
                c, s = np.cos(yaw), np.sin(yaw)
                path = [pre]
                for cmd, ticks in [
                    (probes[2], 5),
                    (commands[u], 30),
                    (commands[v], 35),
                    (hold, 25),
                ]:
                    pose, obs = b.run(scaled(cmd, g), ticks)
                    path.append(pose)
                e = outcome(np.vstack(path), origin, np.array([[c, -s], [s, c]]), yaw)
                np.testing.assert_array_equal(e, errors[32 + i, w, 3, u, v, 1])
                ok = checks(np.asarray(e)).all()
                assert ok == (w == selected)
                rows.append(
                    dict(
                        row=i,
                        seed=2026122432 + i,
                        gain=g,
                        first=u,
                        second=v,
                        max_position_mm=1000 * e[0],
                        max_heading_deg=np.rad2deg(e[1]),
                        min_upright=e[2],
                        success=int(ok),
                    )
                )
    save(folder, "cases", rows)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, default=ROOT)
    replay(p.parse_args().out)
