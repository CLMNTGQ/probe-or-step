"""Replay the first development family on the middle payload for the paper."""

import argparse
from pathlib import Path

import mujoco as mj
import numpy as np
from common import ARMS, FIT, LOADS, ROOT, TILES, bank, physics
from integrate import Bench
from PIL import Image


def render(assets):
    index = 320
    folder = ROOT.parent / "paper" / "figures"
    folder.mkdir(exist_ok=True, parents=True)
    ref = bank(ROOT / "bank")
    assert ref["id"][FIT] == index
    _, _, distance, voltage = physics(index)
    b = Bench(assets)
    start = b.reset(62130000 + 100 * index + 14, LOADS[1] / 1000, distance, voltage)
    b.tile(TILES[7])
    cam = mj.MjvCamera()
    mj.mjv_defaultCamera(cam)
    cam.lookat[:] = [-0.055, 0, 0.123]
    cam.distance = 0.605
    cam.azimuth = 127.0
    cam.elevation = -17.0
    option = mj.MjvOption()
    option.geomgroup[3:] = 0
    with mj.Renderer(b.m, height=430, width=560) as renderer:

        def save(name):
            renderer.update_scene(b.d, camera=cam, scene_option=option)
            Image.fromarray(renderer.render()).save(
                folder / f"{name}.jpg", quality=94, subsampling=0
            )

        save("start")
        for i, action in enumerate(ARMS):
            b.restore(start)
            _, _, packet = b.advance(action, 60, True)
            np.testing.assert_array_equal(
                np.array(packet, dtype="f"), ref["bit_input"][FIT, 1, 0, 7, i]
            )
            save(("forward", "arc")[i])


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--assets", type=Path, required=True)
    render(p.parse_args().assets)
