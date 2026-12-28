"""Offline-only OpenPlot virtual cutter. No hardware backend."""
import argparse,json,math
from pathlib import Path
from datetime import datetime

def square():
    return dict(units='mm',origin='top-left',yAxis='down',feedUnits='mm/min',feed=600,
                passes=1,paths=[[[10,10],[30,10],[30,30],[10,30],[10,10]]])

def validate(p):
    def number(x,limit):
        return type(x) in (int,float) and 0<=x<=limit and math.isfinite(x)
    if not isinstance(p,dict) or any(p.get(k)!=square()[k] for k in ('units','origin','yAxis','feedUnits')):
        raise ValueError('Invalid units or coordinate system')
    if not number(p.get('feed'),3000) or p['feed']<1: raise ValueError('Invalid feed rate')
    paths=p.get('paths')
    if not isinstance(paths,list) or not 1<=len(paths)<=2500: raise ValueError('Invalid path count')
    for line in paths:
        if not isinstance(line,list) or len(line)<4 or line[0]!=line[-1]: raise ValueError('Open or incomplete contour')
        for q in line:
            if not isinstance(q,list) or len(q)!=2 or not number(q[0],114) or not number(q[1],165):
                raise ValueError('Invalid point or point outside mat')
        if len(set(map(tuple,line)))<3: raise ValueError('Too few distinct points')

def run(p,interrupt=None,after=2):
    validate(p)
    if interrupt not in (None,'ABORTED','DISCONNECTED'): raise ValueError('Unknown test')
    events=[]
    pos=[0,0]
    cut=travel=0.
    count=0
    def emit(state):
        events.append(dict(state=state,position=pos,cut_mm=round(cut,5)))
    def result():
        return dict(simulation=True,state=events[-1]['state'],segments=count,
                    cut_mm=round(cut,5),travel_mm=round(travel,5),
                    ideal_seconds=round(cut*60/p['feed'],5),events=events)
    for state in ['DISCONNECTED','CONNECTED','READY','MATERIAL_LOADED']:emit(state)
    # OpenPlot already expands repeated passes into individual paths.
    for line in p['paths']:
        travel+=math.dist(pos,line[0])
        pos=line[0]
        emit('POSITIONED')
        emit('CUTTING')
        for point in line[1:]:
            cut+=math.dist(pos,point)
            count+=1
            pos=point
            if interrupt and count==after:
                emit(interrupt)
                return result()
        emit('TOOL_UP')
    emit('COMPLETED')
    emit('EJECTED')
    return result()

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('plan',nargs='?',type=Path)
    args=parser.parse_args()
    try:
        job=json.loads(args.plan.read_text(encoding='utf-8')) if args.plan else square()
        reports=[run(job,mode) for mode in (None,'ABORTED','DISCONNECTED')]
        for r in reports:print('Simulation',r['state'],r['cut_mm'],'mm ·',r['ideal_seconds'],'s ideal cutting time')
        out=Path('Simulation_'+datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'.json')
        out.write_text(json.dumps(reports,indent=2),encoding='utf-8')
        print(out.resolve())
    except (ValueError,OSError) as exc:raise SystemExit('Error: '+str(exc))
