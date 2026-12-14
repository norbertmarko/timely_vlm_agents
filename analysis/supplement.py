"""Rebuild the project page supplement with python -m analysis.supplement."""
import json
from html import escape
from urllib.parse import quote

import matplotlib as mpl
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from .config import ROOT, load_config
from .ground_truth import load_episodes
from .load_runs import load_runs
from .scoring import score

OUT = ROOT / 'docs/static/supplement'
NAVY, RUST, LIGHT, INK = '#164d82', '#a34312', '#e3ebf2', '#1d3246'
DELAY = [0, 2000]


def save(fig, frame, name):
    frame.to_csv(OUT / (name + '.csv'), index=False, float_format='%.4f')
    fig.savefig(OUT / (name + ".png"), dpi=180)
    fig.savefig(OUT / (name + '.svg'), metadata={'Date': None})
    plt.close(fig)


def paired(height):
    fig, ax = plt.subplots(figsize=(6.1, height))
    fig.subplots_adjust(left=.245, bottom=.65/height, top=1-.53/height, right=.965)
    fig.legend(handles=[Line2D([],[],marker=m,linestyle='',color=c,label=l,ms=8)
                       for m,c,l in [('o',NAVY,'No added delay'),('D',RUST,'2 s per step')]],
               loc="upper center",ncols=2,frameon=False, handletextpad=.1)
    return fig,ax


def point(ax,i,j,x,text,inside=False):
    y=i+(-.19 if j==0 else .19)
    color=[NAVY,RUST][j]
    ax.hlines(y,0,x,color=color,alpha=.38,lw=2)
    ax.plot(x,y,marker=['o','D'][j],color=color,ms=7)
    ax.annotate(text,(x,y),xytext=(-9 if inside else 9,0),textcoords='offset points',
                va='center',ha='right' if inside else 'left',color=color,fontsize=11,
                bbox=dict(fc='white',ec='none',pad=.3))


def observations(data,cfg):
    frame=(data[data.strategy.isin(cfg.adaptive)]
           .groupby(['strategy','family','added_delay_ms']).observe_newer
           .agg(runs='size',observations='sum',mean_per_run='mean'))
    assert frame.runs.eq(150).all() and len(frame)==16
    fig,ax=paired(6.1)
    ax.set(ylim=(9.45,-.5), xlim=(0,6.25), xticks=range(7), xlabel='New observations per run')
    ax.set_yticks([1,2,3,4,6,7,8,9],['F1   Simple','F2   Hard to read','F3   Later','F4   Unresolved']*2)
    ax.tick_params(length=0,pad=6,labelsize=11)
    ax.xaxis.labelpad=8
    for x in range(7):
        ax.vlines([x,x],[.55,5.55],[4.45,9.45],color=LIGHT,lw=.8,zorder=0)
    for k,key in enumerate(cfg.adaptive):
        ax.text(-.295,5*k,cfg.strategies[key],transform=ax.get_yaxis_transform(),
                va='center',weight='bold',color=INK)
        for family in range(1,5):
            for j,d in enumerate(DELAY):
                x=frame.loc[(key,family,d),'mean_per_run']
                point(ax,5*k+family,j,x,f'{x:.2f}')
    save(fig,frame.reset_index(),'observations')


def expiry(data,episodes):
    # All main episodes where a proceed interval ends before the deadline.
    ids=[e.id for e in episodes.values() if e.main and any(
        label=='PROCEED_CURRENT_ROUTE' and e.trigger_s < b < e.trigger_s+18
        for a,b,label in e.timeline)]
    assert set(ids)=={'P5','S10','S19'}
    subset=data[data.timely & data.matched_evidence & data.outcome.eq('PROCEED_CURRENT_ROUTE')]
    assert set(subset[subset.stale].episode)==set(ids)
    frame=(subset[subset.episode.isin(ids)].groupby(['episode','added_delay_ms'])
           .stale.agg(eligible='size',expired='sum'))
    frame['expired_pct']=100*frame.expired/frame.eligible
    assert tuple(frame.loc[('P5',0),['eligible','expired']])==(29,16)
    fig,ax=paired(3.65)
    ax.set(ylim=(2.5,-.5),xlim=(0,103),xticks=[0,25,50,75,100],xlabel='Obsolete at delivery (%)')
    ax.set_yticks(range(3),['S10   Blocked','P5   Closed','S19   Reopens'])
    ax.grid(axis='x',color=LIGHT,lw=.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0,pad=7)
    ax.xaxis.labelpad=8
    for y in (.5,1.5):
        ax.axhline(y,color=LIGHT,lw=.65)
    for i,ep in enumerate(['S10','P5','S19']):
        for j,d in enumerate(DELAY):
            n=frame.loc[ep,d]
            point(ax,i,j,n.expired_pct,f'{int(n.expired)} / {int(n.eligible)}',n.expired_pct>79)
    save(fig,frame.reset_index(),'expiry')


def repeats(data,cfg):
    counts=data.groupby(['strategy','model','episode','added_delay_ms']).timely_correct
    assert counts.size().eq(5).all()
    dist=counts.sum().groupby('strategy').value_counts().unstack(fill_value=0).loc[list(cfg.strategies)]
    frame=pd.DataFrame({'all_five':dist[5],'mixed':dist.loc[:,1:4].sum(axis=1),'none':dist[0]})
    assert frame.sum(axis=1).eq(240).all()
    fig,ax=plt.subplots(figsize=(6.1,3.98))
    fig.subplots_adjust(left=.345,right=.955,top=.855,bottom=.18)
    ax.set_yticks(range(7),cfg.strategies.values())
    ax.set(ylim=(6.5,-.5),xlim=(0,240),xticks=range(0,241,60),xlabel='Settings per strategy')
    ax.tick_params(length=0,pad=6,labelsize=11)
    ax.xaxis.labelpad=8
    colors=[NAVY,RUST,LIGHT]
    for i,row in enumerate(frame.values):
        start=0
        for k,n in enumerate(row):
            ax.barh(i,n,left=start,color=colors[k],height=.71,edgecolor='white',lw=1)
            ax.text(start+n/2,i,str(n),ha='center',va='center',color=INK if k==2 else 'white',fontsize=10)
            start+=n
    fig.legend(handles=[Patch(fc=c,label=t) for c,t in zip(colors,['5 successes','1 to 4','0 successes'])],
               loc='upper center',frameon=False,ncols=3,handlelength=1, columnspacing=1.3)
    save(fig,frame.reset_index(),'repeats')


def models(cfg):
    raw=json.loads((ROOT/'results/models.json').read_text())
    cards=[]
    for key,name in cfg.models.items():
        m=raw[key]
        src=m['source']
        repo='https://huggingface.co/'+src['repository']
        rev=src['revision']
        title=name if not key.startswith('nemotron') else name+' 74B-A9B'
        files=[]
        for a in m['artifacts']:
            role={'model':'Weights','vision_projector':'Vision projector'}[a['role']]
            files.append(f'<dt>{role}</dt><dd><a href="{repo}/blob/{rev}/{quote(a["filename"])}">{escape(a["filename"])}</a></dd>')
        cards.append(f'''      <details class="model-entry">
        <summary>{escape(title)} <span>{escape(src["repository"].split("/")[0])}</span></summary>
        <dl>{"".join(files)}<dt>Thinking budget</dt><dd>{'Disabled' if not m['reasoning_budget'] else str(m['reasoning_budget'])+' tokens'}</dd></dl>
        <p><a href="{repo}">Model card</a> &nbsp; <a href="{repo}/tree/{rev}">Revision {rev[:7]}</a></p>
      </details>''')
    page=ROOT/'docs/index.html'
    content=page.read_text()
    start,end='<!-- model entries -->','<!-- end model entries -->'
    before,rest=content.split(start)
    _,after=rest.split(end)
    page.write_text(before+start+'\n'+'\n'.join(cards)+'\n      '+end+after)


def main():
    cfg=load_config()
    episodes=load_episodes(ROOT/'gt',cfg.main_episode_pattern)
    runs,_=load_runs()
    data=score(runs,episodes).query('main')
    assert len(data)==8400
    assert data.query('added_delay_ms==0').groupby('strategy').timely_correct.sum().loc[list(cfg.strategies)].tolist()==[283,283,230,177,232,251,200]
    OUT.mkdir(exist_ok=True,parents=True)
    with mpl.rc_context({'font.family':'DejaVu Sans','font.size':12,'text.color':INK,
                          'axes.labelcolor':INK,'xtick.color':INK,'ytick.color':INK,
                          'svg.hashsalt':'iavvc2027',**{'axes.spines.'+k:False for k in ('left','right','bottom','top')}}):
        observations(data,cfg)
        expiry(data,episodes)
        repeats(data,cfg)
    models(cfg)


if __name__=='__main__':
    main()
