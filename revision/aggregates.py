"""Arithmetic on saved summaries only. Does not recreate missing episode-level intervals."""
import runpy, json
from pathlib import Path
import numpy as np
from collections import Counter
lib=runpy.run_path('revision/replay.py')
read, close = lib['read'],lib['close']
o={}
def final(d):
    return [d['mean'][-1],*d['ci95'][-1]]
def seq(n):
    return read('sequential-pushing/'+n+'-results.json')
d=read('adaptation-frontier/bayesian-results.json')
for r in d['rows']:
    v=np.array(r['values'])
    close(v[:,1]-v[:,0],r['gaps'])
    o[r['regime']]=[v*256,np.array(r['gaps']+[r['forecast_gaps'][1]])*100,r['gap_intervals'][1]]
o['latent forecast']=read('adaptation-frontier/latent-results.json')['rows'][-1]['forecast_gaps'][1]
o['frontier pooled']=d['gains'],d['intervals']
for name in ['timing','stop-menu']:
    f='adaptation-'+name+'/'
    r=read(f+'results.json')['rows'][0]
    b=r['methods']['Bayesian']
    o[name]=[np.array(b['observed'])*256,np.array(r['oracle_rates'])*256,
             np.diff(b['forecast'][1][2:])*100,b['roll_vs_matched_walk'][1][1],
             b['full_selected_vs_pose_selected_with_full_continuation'],
             r['methods']['Latent']['choice'],np.array(r['methods']['Latent']['observed'])*256]
ctrl=read('adaptation-timing/continuation-control.json')
o['timing control']=[np.array(v)*96 for v in ctrl['hindsight_ceiling'].values()]
r=read('adaptation-stop-menu/reachability.json')[0]
o['menu ceiling']=256*(r['fixed_1_20_s'][1]+np.array([0,r['expansion_gain'][1]['mean']]))
r=read('adaptation-stop-menu/latent-diagnostic.json')[0]['variants']['Reconstructed']
o['reconstructed']=[r['fit_outcome_change'],256*r['gain_over_empirical_choice']['mean']]
d=seq('delayed')
o['release']=[(r['retention'],r['probe_minus_skip']['mean'][2]) for r in d['cases'] if r['delay_s']==12 and r['reliability']==.5]
o['delayed']=[len(d['cases']),*[final(d['selected_minus_'+k]) for k in ('skip','probe')]]
for k,v in seq('push').items():
    o[k]=[v['probe_rate'],*[final(v[n]) for n in ('gain_over_direct','anticipation','forced_probe_gain','history_vs_latest','forced_trace')]]
for k,v in seq('grid').items():
    o['grid '+k]=[final(v[n]['physical_minus_method']) for n in ('prototypes','bilinear')]+[final(v['physical']['horizon_gain'])]
for k,v in seq('recurrent').items():
    for m in v.values():
        close(np.mean(m['fit_utilities'],axis=0),m['utility'])
    gain=np.subtract(v['memory']['utility'],v['latest']['utility'])
    close(gain,v['memory']['gain_over_latest']['mean'])
    o['recurrent '+k]=[v['latest']['hits'][-1],v['memory']['hits'][-1],gain[-1],final(v['memory']['gain_over_latest']),final(v['ranked']['gain_over_memory'])]
d=seq('choice')
o['choices']=[np.max(d['choices']),*[final(d[m]['anticipation']) for m in ('familiar','dry','mixed')]]
for k,v in read('sequential-microduck/duck-results.json').items():
    o['pilot '+k]={m:[sum(r['hits']),r['changed_trajectory'],r['upright']] for m,r in v.items()}
for k,v in read('two-timescale/push.json')['cases'].items():
    for m in v.values():
        scores=np.mean(m['fit_scores'],axis=0)
        close(scores,m['score']['mean'])
        close(scores[-1]-scores[1],m['late']['mean'][0])
    a=v['adaptive']
    close(a['late']['mean'][0]-v['slow']['late']['mean'][0],a['late_vs_slow']['mean'][0])
    o['late '+k]=[[m['late']['mean'][0] for m in v.values()],final(a['late_vs_slow']),final(a['late_vs_swapped']),final(a['anticipation'])]
    o['gate '+k]=[a['gate']['mean'][4],a['gate_vs_stable']['mean'][4],a['gate_vs_stable']['ci95'][4],a['prior']['mean'][3],[[m['mae']['mean'][i]*1000 for m in v.values()] for i in [4,7]]]
for k,v in read('two-timescale/delay.json').items():
    a,b,u,test,skip=v['pooled']['mean']
    close([a,b],[u-skip,u-test])
    o[k]=[v['pooled'],[[r[n] for n in ('rho','cue','estimate','analytic','buy')] for r in v['cases']]]
d=read('contact-jepa/diagnostics.json')
v=[d['details']['jepa'+str(i)] for i in (11,29,47)]
o['prediction']=[np.mean([r['pred_rank'] for r in v]),*[np.mean([r[n][-1] for r in v]) for n in ('mse','wrong_action','wrong_contact','mm')]]
o['readouts']={k:g['mean'][-1] for k,g in d['errors'].items()}
def mlp(a,h,b):
    return (a+1)*h+(h+1)*b
for k,w in [('jepa',16),('direct',4)]:
    p=mlp(4,48,16)+32+mlp(31,48,16)+mlp(36,64,32)+mlp(42,96,3*w)+mlp(32,48,w)
    assert p==read('contact-jepa/training.json')[k+'11']['trainable']
    o[k+' params']=p
o['endpoint gains']=[float(r['pivot'])-float(r['walk']) for r in read('prior-intervention/endpoints.csv')]
p=read('world-model-v1/physical-pilot.csv')
o['planned trials']=[len(p),len(set(r['day'] for r in p)),dict(Counter(r['block'] for r in p))]
print(json.dumps(o,indent=2,default=lambda v:v.tolist()))
