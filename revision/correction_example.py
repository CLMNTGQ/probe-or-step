"""Render one pre-existing boundary replay and verify its errors against the compact bank."""

import argparse
import copy
import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mujoco as mj
import numpy as np
from calibration_walk import Bench, approach, commands, hold, probes, scaled
from correction_walk import outcome

ROOT = Path(__file__).resolve().parent


def replay(b, renderer, cam, gain, ticks):
    origin, yaw, pre, _ = approach(b, 32)
    c, s = np.cos(yaw), np.sin(yaw)
    basis = np.array([[c, -s], [s, c]])
    seq = [pre]
    for v, n in [(probes[2], 5), (commands[0], 30), (commands[3], ticks), (hold, 25)]:
        seq.append(b.run(scaled(v, gain), n)[0])
    path = np.vstack(seq)
    errors = outcome(path, origin, basis, yaw)
    # MuJoCo reevaluates geometry on a copy of the final integrated state solely for display.
    state = copy.copy(b.d)
    mj.mj_forward(b.m, state)
    opt = mj.MjvOption()
    opt.geomgroup[3:] = 0
    renderer.update_scene(state, camera=cam, scene_option=opt)
    return renderer.render(), ((path[:, :2] - origin) @ basis) * 1000, errors


def plate(bank, out):
    b = Bench(Path(os.environ["RL"]).resolve(), Path(os.environ["WALK"]).resolve())
    cam = mj.MjvCamera()
    mj.mjv_defaultCamera(cam)
    cam.lookat[:] = [0.149, 0.04, 0.119]
    cam.distance = 0.457
    cam.azimuth = 153.0
    cam.elevation = -17.0
    plt.rcParams.update(
        {
            "font.size": 10,
            "text.color": "#172639",
            "axes.labelcolor": "#324356",
            "axes.edgecolor": "#a2afbb",
            "xtick.color": "#324356",
            "ytick.color": "#324356",
        }
    )
    fig, ax = plt.subplots(2, 3, figsize=(11.5, 7.3), gridspec_kw={"width_ratios": [1, 1, 1.08]})
    fig.subplots_adjust(left=0.085, right=0.97, top=0.779, bottom=0.142, wspace=0.23, hspace=0.34)
    fig.text(0.028, 0.936, "One movement, two hidden yaw gains", fontsize=18, weight="bold")
    fig.text(
        0.028,
        0.886,
        "MuJoCo replay   /   first validation start   /   negative yaw pulse   /   correction pair (0, 3)   /   same 0.5 s hold",
        color="#52667a",
    )
    for k, title in enumerate(["1.2 s correction", "1.3 s correction", "Approach to the goal"]):
        x = ax[0, k].get_position()
        fig.text((x.x0 + x.x1) / 2, 0.815, title, ha="center", weight="bold", size=12)
    with mj.Renderer(b.m, height=460, width=610) as renderer:
        for i, g in enumerate([0.6, 1.4]):
            p = ax[i, 2]
            p.add_patch(plt.Circle((150, 40), 10, facecolor="#dae5ef", ec="#52667a", fill=True))
            p.plot(150, 40, "+", ms=8, c="#163859")
            p.set(
                xlim=(98, 191),
                ylim=(6, 72),
                aspect="equal",
                xlabel="Forward (mm)" if i else None,
                ylabel="Lateral (mm)",
            )
            p.spines[["top", "right"]].set_visible(False)
            p.tick_params(labelsize=8)
            p.grid(color="#e4e9ef", lw=0.6, zorder=0)
            p.set_axisbelow(True)
            for d, ticks in enumerate((30, 35)):
                img, path, err = replay(b, renderer, cam, g, ticks)
                np.testing.assert_array_equal(err, bank[i, 3, 0, 3, d])
                print(g, ticks, err)
                a = ax[i, d]
                a.imshow(img)
                a.set_axis_off()
                if d == 0:
                    a.text(
                        -0.1,
                        0.5,
                        f"Gain {g}",
                        transform=a.transAxes,
                        rotation=90,
                        ha="center",
                        va="center",
                        weight="bold",
                        fontsize=12,
                    )
                color = ("#00776f", "#c45217")[d]
                a.text(
                    0.5,
                    -0.102,
                    f"{err[0] * 1000:.1f} mm   /   {np.rad2deg(err[1]):.1f}°",
                    ha="center",
                    transform=a.transAxes,
                    color=color,
                    weight="bold",
                )
                p.plot(*path.T, ls=("-", "--")[d], color=color, lw=1.6)
                p.plot(*path[-10:].T, ls="none", marker=("o", "^")[d], ms=3.4, color=color)
    fig.text(
        0.028,
        0.059,
        "Below each frame are the largest position and heading errors over the last ten samples. Limits are 10 mm and 10°.",
        fontsize=10,
        color="#52667a",
    )
    fig.text(
        0.028,
        0.027,
        "The circle marks the goal tolerance. Final samples are dots after 1.2 s of correction and triangles after 1.3 s.",
        fontsize=10,
        color="#52667a",
    )
    fig.savefig(out, dpi=155, pil_kwargs={"quality": 94, "subsampling": 0})
    plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--bank", type=Path, default=ROOT / "correction_bank32.npz")
    p.add_argument("--out", type=Path, default=ROOT / "correction_example.jpg")
    args = p.parse_args()
    with np.load(args.bank) as f:
        assert int(f["seed"][0]) == 2026122432
        plate(f["errors"][0], args.out)
