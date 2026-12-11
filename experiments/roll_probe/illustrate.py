"""Render matched MuJoCo forks and annotate the timing of the decision."""
import argparse
from pathlib import Path
import matplotlib.pyplot as plt
import mujoco as mj
import numpy as np
from collect import Bench, GESTURES

def illustrate(rl, walk, out):
    b=Bench(rl.resolve(),walk)
    snap=b.reset(14024)
    camera=mj.MjvCamera()
    camera.lookat[:]=[*b.d.xpos[b.root,:2],.1]
    camera.distance,camera.azimuth,camera.elevation=.43,128,-13
    fig=plt.figure(figsize=(9,4.8),layout='constrained')
    gs=fig.add_gridspec(3,3,height_ratios=[.32,1,.6])
    heading=fig.add_subplot(gs[0,:])
    heading.axis('off')
    heading.text(.5,.75,'What is one diagnostic movement worth?',ha='center',weight='bold',fontsize=17)
    heading.text(.5,.15,'Same starting pose, hidden support, target and 2.2 s deadline',ha='center',fontsize=11)
    with mj.Renderer(b.m,height=300,width=400) as renderer:
        for i,((cmd,roll),title) in enumerate(zip(GESTURES,['Walk forward','Probe with +10° roll','Probe with −10° roll'])):
            b.restore(snap)
            b.m.geom_solref[b.floor]=[.065,1]
            b.p.body_cmd[:]=0
            b.p.body_cmd[3]=roll
            b.run(cmd,25)
            renderer.update_scene(b.d,camera=camera)
            ax=fig.add_subplot(gs[1,i])
            ax.imshow(renderer.render())
            ax.set_title(title,fontsize=12)
            ax.axis('off')
    ax=fig.add_subplot(gs[2,:])
    ax.set(xlim=(0,1),ylim=(0,1))
    ax.axis('off')
    positions=[.14,.50,.86]
    for x,label,detail in zip(positions,['Before moving','After 0.5 s','At 2.2 s'],
        ['Use history to choose\nwalk or probe','Read gyro and joints;\nchoose the next command','Score the same position\nand heading target']):
        ax.text(x,.76,label,ha='center',weight='bold',color='#166c70',fontsize=12)
        ax.text(x,.37,detail,ha='center',va='center',fontsize=10)
    for x in [.30,.66]:
        ax.annotate('',(x+.035,.55),(x-.035,.55),arrowprops=dict(arrowstyle='->',color='#607580'))
    fig.savefig(out/'decision.png',dpi=180)
    fig.savefig(out/'decision.pdf',dpi=155)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ['rl','walk','out']:
        p.add_argument(k,type=Path)
    a=p.parse_args()
    illustrate(a.rl,a.walk,a.out)
