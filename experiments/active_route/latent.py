"""Exploratory support-label-free model using paired simulator outcomes."""
import sys
import json
from pathlib import Path
import numpy as np
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from scipy.spatial import cKDTree
from pilot import load, Bench, ANGLE, RADIUS, wrap
from route import World, mission, GOALS, grid


class Reader:
    def __init__(self, packets, targets, clusters):
        self.map = make_pipeline(StandardScaler(), Ridge(alpha=10)).fit(packets, targets)
        self.clusters = clusters

    def predict(self, packets):
        return self.clusters.predict(self.map.predict(packets))


class Latent(World):
    def __init__(self, directory, seed):
        paths, features = load(directory, 20000, 24)
        # Discard support identities. Preserve forks from the same initial state.
        paths = paths.reshape(96,4,10,110,4)[...,-10:,:3].astype(float)
        packets = np.concatenate([view[1] for view in features], axis=2).reshape(96,4,-1).astype(float)
        desc = (paths.mean(-2)/[RADIUS,RADIUS,ANGLE]).reshape(96,-1)
        pca = PCA(n_components=8, svd_solver='full').fit(desc[:48])
        targets = pca.transform(desc)
        clusters = KMeans(4, random_state=seed, n_init=20).fit(targets[:48])
        states = clusters.predict(targets)
        self.channel = np.full((4,4,4), .25)
        self.models = {}
        for g in range(4):
            reader = Reader(packets[:48,g], targets[:48], clusters)
            self.models[g,1] = reader
            signals = reader.predict(packets[48:,g])
            np.add.at(self.channel[g], (states[48:],signals), 1)
        self.channel /= self.channel.sum(-1, keepdims=True)
        self.rewards = []
        for goal in GOALS:
            distance = np.linalg.norm(paths[...,:2]-goal[:2],axis=-1).max(-1)
            angle = abs(wrap(paths[...,2]-goal[2])).max(-1)
            value = -distance/RADIUS-angle/ANGLE
            self.rewards.append([value[states==i].mean(0) for i in range(4)])
        self.rewards = np.array(self.rewards)
        self.grid = grid()
        self.tree = cKDTree(self.grid)
        self.cache = {blind:self.solve(blind) for blind in (False,True)}


if __name__ == '__main__':
    _, fit, rl, walk, out, shard, count = sys.argv
    model = Latent(Path(fit), 11)
    bench = Bench(Path(rl).resolve(), Path(walk))
    friction = bench.m.geom_friction[bench.floor].copy()
    for seed in range(31000+int(shard),31024,int(count)):
        for arm in ('full','blind','latest','myopic'):
            dest = Path(out)/f'{seed}-latent_{arm}.json'
            dest.write_text(json.dumps(mission(bench, model, seed, arm, friction)))
