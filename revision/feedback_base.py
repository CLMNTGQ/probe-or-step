"""Reconstruct the exact archived predictors into a disposable cache."""
from pathlib import Path
import sys
import torch
import numpy as np
import consequence_data as data
from consequence_train import train


def reconstruct(task,i,folder):
    bank = getattr(data,task)()
    seed = int(data.rng(162+i).integers(2**31))
    pred,diag,model,target = train(bank,'jepa',seed,return_model=True)
    with np.load('revision/consequence_metrics.npz') as prev:
        assert np.array_equal(data.metrics(pred,bank[-1]),prev[task+'_jepa'][i])
        assert np.array_equal(diag,prev[task+'_jepa_diag'][i])
    first = pred[-1].argmax(-1)//bank[1][0].shape[-1]**2
    torch.save(dict(model=model.state_dict(),target=target.state_dict(),
                    first=torch.tensor(first)),Path(folder)/f'{task}{i}.pt')
    print(task,i,'exact archived metrics',flush=True)


if __name__=='__main__':
    reconstruct(sys.argv[1],int(sys.argv[2]),sys.argv[3])
