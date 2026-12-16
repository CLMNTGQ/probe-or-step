"""Post hoc feasibility by constraint. No threshold selection."""
from pathlib import Path
import numpy as np
import sys

root = Path(sys.argv[1])
parts = []
for j in (32,48):
    with np.load(root/f'calibration_errors{j}.npz') as raw:
        parts.append(raw['errors'])
for k in (4,9):
    e = np.concatenate(parts)[:,:,1:,:k,:k].reshape(32,2,2,-1,3)
    print('Commands per slot',k)
    pos = e[...,0]<=.01
    yaw = e[...,1]<=np.deg2rad(10)
    up = e[...,2]>=.5
    for name,y in [('all',pos&yaw&up),('position and upright',pos&up),('heading and upright',yaw&up)]:
        both = y.any(-1).all(1)
        shared = y.all(1).any(-1)
        print(name,'starts feasible in both states per sign',both.sum(0),
              'either sign',both.any(1).sum(),'shared',shared.any(1).sum(),
              'conflicting plans for at least one sign',(both&~shared).any(1).sum(),
              'feasible per member',y.any((2,3)).sum(0))
