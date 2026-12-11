"""Render fixed C/D branches and check each pose trace against the evaluation archive."""

import argparse
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
import mujoco as mj
import numpy as np
from collect import Bench, DESIGN, FIRST


def render(args):
    bench = Bench(args.rl.resolve(), args.walk)
    start = bench.reset(7000)
    origin = start[0].xpos[bench.root, :2].copy()
    rot = start[0].xmat[bench.root].reshape(3, 3)
    yaw = np.arctan2(rot[1, 0], rot[0, 0])
    basis = np.array([[np.cos(yaw), -np.sin(yaw)], [np.sin(yaw), np.cos(yaw)]])
    camera = mj.MjvCamera()
    camera.lookat[:] = [*(origin + [0.07, 0.015]), 0.12]
    camera.distance, camera.azimuth, camera.elevation = 0.55, 116, -19
    fig, axes = plt.subplots(
        2, 4, figsize=(11, 4.35), gridspec_kw={"width_ratios": [1, 1, 1, 1.22]}
    )
    fig.subplots_adjust(
        left=0.037, right=0.99, top=0.89, bottom=0.07, hspace=0.16, wspace=0.07
    )
    with (
        np.load(args.data / "7000.npz") as ref,
        mj.Renderer(bench.m, height=360, width=480) as renderer,
    ):
        for i, action in enumerate([2, 3]):
            bench.restore(start)
            bench.m.geom_solref[bench.floor] = [0.065, 1]
            pose = []
            for j, (cmd, n) in enumerate(
                [
                    (FIRST["probe"], 25),
                    (DESIGN["continuations"][action], 60),
                    ((0, 0, 0), 25),
                ]
            ):
                samples, _ = bench.run(cmd, n)
                pose.extend(samples)
                renderer.update_scene(bench.d, camera=camera)
                axes[i, j].imshow(renderer.render())
                axes[i, j].axis("off")
            pose = np.asarray(pose)
            pose[:, :2] = (pose[:, :2] - origin) @ basis
            pose[:, 2] = np.arctan2(np.sin(pose[:, 2] - yaw), np.cos(pose[:, 2] - yaw))
            (idx,) = np.flatnonzero((ref["keys"] == [65, 1, action, 60]).all(1))
            np.testing.assert_allclose(pose, ref["pose"][idx, :110], atol=2e-7, rtol=0)
            ax = axes[i, -1]
            path = pose[:, :2] * 100
            ax.add_patch(Circle((15, 4), 4, fc="#e3eeeb", ec="#88a69f"))
            ax.plot(*path.T, color="#166d67", lw=1.8)
            ax.plot(*path[-1], "s", color="#a44d21", ms=5)
            ax.plot(15, 4, "+", color="#47545a")
            ax.set(xlim=(-2, 23), ylim=(-4, 12), aspect="equal")
            ax.tick_params(labelsize=8)
            ax.grid(alpha=0.2)
            ax.text(
                0.02,
                0.98,
                "C" if i == 0 else "D",
                va="top",
                transform=ax.transAxes,
                weight="bold",
            )
            fig.text(
                0.014,
                0.69 - 0.45 * i,
                "C" if i == 0 else "D",
                fontsize=13,
                weight="bold",
            )
    for ax, title in zip(
        axes[0], ["0.50 s · pivot", "1.70 s · turn", "2.20 s · hold", "Trunk path (cm)"]
    ):
        ax.set_title(title, fontsize=11)
    fig.savefig(args.output, dpi=180, pil_kwargs={"quality": 89})
    plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for key in ["rl", "walk", "data", "output"]:
        p.add_argument("--" + key, type=Path, required=True)
    render(p.parse_args())
