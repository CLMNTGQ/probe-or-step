"""Render one archived held-out pair and draw the experimental protocol."""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Circle
import mujoco as mj
import numpy as np

from bayes import read_runs
from rollouts import Bench, FIRST, FOLLOW, SUPPORTS

COLORS = {"direct": "#167773", "probe": "#a34c1e"}
SEED, SUPPORT, ACTION = 1000, "firm", 1


def protocol(output):
    fig, ax = plt.subplots(figsize=(9, 2.45), layout="constrained")
    ax.set(xlim=(0, 10), ylim=(0, 3))
    ax.axis("off")
    for x, title in [(1, "Restore"), (3.3, "First 0.5 s"), (6.2, "Next 1.6 s"), (9, "Final 0.5 s")]:
        ax.text(x, 2.75, title, ha="center", weight="bold", fontsize=13)
    def box(x, y, label, color):
        ax.text(x, y, label, color=color, ha="center", va="center", fontsize=11,
                bbox=dict(boxstyle="round,pad=0.45", facecolor="white", edgecolor=color))
    def arrow(a, b):
        ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="->", color="#64737a"))
    box(1, 1.48, "Shared\nstart", "#263840")
    for y, branch, title in [(2.05, "direct", "Walk forward"), (.9, "probe", "Pivot left")]:
        arrow((1.45, 1.48), (2.49, y))
        box(3.3, y, title, COLORS[branch])
        arrow((4.12, y), (5.0, y))
        box(6.2, y, "3 continuations", COLORS[branch])
        arrow((7.36, y), (8.35, 1.48))
    box(9, 1.48, "Stop &\nscore", "#263840")
    ax.text(5, .12, "Repeat on each of two supports. Score the final ten pose samples.", ha="center", fontsize=10)
    for ext in ("svg", "pdf"):
        fig.savefig(output / f"protocol.{ext}")
    plt.close(fig)


def replay(rl, walk, output):
    bench = Bench(rl.resolve(), walk)
    archive = read_runs(output / "rollouts.jsonl.gz")
    start = bench.reset(SEED)
    origin = start[0].xpos[bench.root, :2].copy()
    rot = start[0].xmat[bench.root].reshape(3, 3)
    yaw = np.arctan2(rot[1, 0], rot[0, 0])
    basis = np.array([[np.cos(yaw), -np.sin(yaw)], [np.sin(yaw), np.cos(yaw)]])
    camera = mj.MjvCamera()
    camera.lookat[:] = [*(origin + [0.07, 0.01]), .12]
    camera.distance, camera.azimuth, camera.elevation = .54, 116, -18
    fig, axes = plt.subplots(2, 3, figsize=(9, 4.65))
    fig.subplots_adjust(left=.095, right=.995, bottom=.015, top=.91, wspace=.02, hspace=.02)
    plan, ax = plt.subplots(figsize=(6, 3.25), layout="constrained")
    ax.add_patch(Circle((15, 4), 4, facecolor="#e6edeb", edgecolor="#798c87", lw=1))
    ax.plot(15, 4, "+", color="#314d48")
    ax.annotate("Target", (15, 4), (19, 7), arrowprops=dict(arrowstyle="-", color="#64737a"))
    with mj.Renderer(bench.m, height=360, width=480) as renderer:
        for i, (branch, cmd) in enumerate(FIRST.items()):
            bench.restore(start)
            bench.m.geom_solref[bench.floor] = [SUPPORTS[SUPPORT], 1]
            poses = []
            for j, (command, ticks) in enumerate([(cmd, 25), (FOLLOW[ACTION], 80), ((0, 0, 0), 25)]):
                samples, _ = bench.run(command, ticks)
                poses.extend(samples)
                renderer.update_scene(bench.d, camera=camera)
                axes[i, j].imshow(renderer.render())
                axes[i, j].set_xticks([])
                axes[i, j].set_yticks([])
                for spine in axes[i, j].spines.values():
                    spine.set_visible(False)
            poses = np.asarray(poses)
            xy = (poses[:, :2] - origin) @ basis
            heading = np.arctan2(np.sin(poses[:, 2]-yaw), np.cos(poses[:, 2]-yaw))
            stored = archive[SEED, SUPPORT, branch, ACTION]["dwell"]
            np.testing.assert_allclose(np.column_stack((xy, heading))[-10:], stored, rtol=0, atol=6e-9)
            x, y = 100 * xy.T
            ax.plot(x, y, color=COLORS[branch], ls="-" if i == 0 else "--", label=branch.capitalize())
            ax.scatter(x[24], y[24], s=30, color=COLORS[branch], zorder=3)
            ax.plot(x[-1], y[-1], "s", color=COLORS[branch], ms=5)
            axes[i, 0].set_ylabel(branch.capitalize(), color=COLORS[branch], weight="bold")
    for panel, title in zip(axes[0], ["0.50 s  ·  First motion", "2.10 s  ·  End of turn", "2.60 s  ·  End of hold"]):
        panel.set_title(title, fontsize=11)
    fig.savefig(output / "mujoco-replay.jpg", dpi=190, pil_kwargs={"quality":89})
    plt.close(fig)
    ax.set(xlabel="Forward (cm)", ylabel="Left (cm)", aspect="equal")
    ax.grid(alpha=.18)
    ax.legend(loc="upper left", frameon=False)
    for ext in ("svg", "pdf"):
        plan.savefig(output / f"replay-paths.{ext}")
    plt.close(plan)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--rl", type=Path, required=True)
    cli.add_argument("--walk", type=Path, required=True)
    cli.add_argument("--output", type=Path, required=True)
    args = cli.parse_args()
    protocol(args.output)
    replay(args.rl, args.walk, args.output)
