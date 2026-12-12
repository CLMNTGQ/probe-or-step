"""Exploratory continuous belief interpolation on ordered cumulative coordinates."""
from pathlib import Path
import sys
import json
import numpy as np
from route import Bench, mission
from latent import Latent


class Smooth(Latent):
    def branches(self, priors, blind):
        prob, posterior, _ = super().branches(priors,blind)
        from route import TRANSITION
        scale = 12
        cumulative = np.cumsum(posterior @ TRANSITION,axis=-1)[...,:3]*scale
        base = np.floor(cumulative).astype(int)
        frac = cumulative-base
        order = np.argsort(-frac,axis=-1,kind='stable')
        f = np.take_along_axis(frac,order,axis=-1)
        weights = -np.diff(f,axis=-1,prepend=1.,append=0.)
        # Raise coordinates in descending order of fractional parts.
        steps = np.eye(3)[order].cumsum(axis=-2)
        vertices = base[...,None,:]+np.concatenate([np.zeros_like(steps[...,:1,:]),steps],axis=-2)
        simplexes = np.diff(vertices,axis=-1,prepend=0.,append=float(scale))/scale
        distance, indices = self.tree.query(simplexes)
        assert np.all(distance[weights>1e-10]<1e-8)
        np.testing.assert_allclose((self.grid[indices]*weights[...,None]).sum(-2),
                                   posterior @ TRANSITION,atol=1e-10)
        return prob, posterior, (indices,weights)

    def q(self,t,branches,future):
        prob, posterior, (idx,weights) = branches
        from route import COST
        values = np.einsum('bgoc,cga->bgoa', posterior, self.rewards[t]).max(-1)
        return (prob*(values+(future[idx]*weights).sum(-1))).sum(-1)-COST


if __name__ == '__main__':
    _, fit, rl, walk, out, shard, count = sys.argv
    model = Smooth(Path(fit),11)
    bench = Bench(Path(rl).resolve(), Path(walk))
    friction = bench.m.geom_friction[bench.floor].copy()
    for seed in range(31000+int(shard),31024,int(count)):
        for arm in ('full','blind'):
            dest = Path(out)/f'{seed}-smooth_{arm}.json'
            dest.write_text(json.dumps(mission(bench, model, seed, arm, friction)))
