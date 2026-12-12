"""Adapter from a contact embedding predictor to the active-route planner."""
import numpy as np
from scipy.spatial import cKDTree
import torch

from route import World, grid
from interpolate import Smooth
from network import ContactPredictor


class Signal:
    def __init__(self,net,g,prototypes):
        self.net,self.g,self.prototypes = net,g,prototypes

    @torch.no_grad()
    def predict(self,packets):
        g = torch.full((len(packets),),self.g,dtype=torch.long)
        y = self.net(torch.as_tensor(packets,dtype=torch.float32),g).flatten(1).numpy()
        return np.square(y[:,None]-self.prototypes[None]).sum(-1).argmin(-1)


class ContactWorld(Smooth):
    def __init__(self,path,smooth=False):
        data = torch.load(path,weights_only=True,map_location='cpu')
        self.net = ContactPredictor(data['mode'])
        self.net.load_state_dict(data['network'])
        self.net.eval()
        self.channel = data['channel'].numpy()
        self.rewards = data['rewards'].numpy()
        self.models = {(g,1): Signal(self.net,g,data['prototypes'][:,g].numpy()) for g in range(4)}
        self.grid = grid()
        self.tree = cKDTree(self.grid)
        self.smooth = smooth
        self.cache = {blind:self.solve(blind) for blind in (False,True)}

    def branches(self,priors,blind):
        fn = Smooth.branches if self.smooth else World.branches
        return fn(self,priors,blind)

    def q(self,t,branches,future):
        fn = Smooth.q if self.smooth else World.q
        return fn(self,t,branches,future)
