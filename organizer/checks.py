"""Organizer grading. Run only in a disposable, offline environment."""
from copy import deepcopy
from importlib import import_module
from pathlib import Path
from random import Random
import argparse, json, sys
from cases import BUILDS

# Compare only the targeted output fields. This preserves credit for unrelated fixes.
PROJECTIONS={
 'access': ['workspaces','ids','Findings','export']+['findings']*6,
 'forecast':['stores','ids','Mean error','export','forecast','forecast','forecast','request','forecast','order'],
 'printflow':['states','ids','Printed pages','export','states','states','states','plan','states','plan'],
 'ledger':['providers','closes','difference','export','net','net','net','net','net','fees'],
}
ROW_KEYS={'workspaces':'workspace','ids':'id','stores':'store','states':'state','providers':'provider','closes':'close'}
CARD_KEYS={'Findings','Mean error','Printed pages'}
OUTPUT_KEYS={'export','plan','fees'}

def take(result,field):
    if field in OUTPUT_KEYS:
        return result[field]
    if field in CARD_KEYS:
        return result['cards'][field]
    if field=='findings':
        return {r['id']:sorted(r['evidence'].split(' · ')) for r in result['rows']}
    if field in ROW_KEYS:
        return [r[ROW_KEYS[field]] for r in result['rows']]
    return {r['id']:r[field] for r in result['rows']}

def probe_cases(track,seed):
    _,sample,isolated=BUILDS[track](seed)
    _,_,extra=BUILDS[track](seed+327)
    rng=Random(seed)
    for i,(a,b) in enumerate(zip(isolated,extra),1):
        variant=deepcopy(b)
        for key in ('reports','session_records','sales','events','entries','payouts'):
            if key in variant:
                rng.shuffle(variant[key])
        boundary=deepcopy(variant)
        if i==9 and track=='access':
            revised=next(r for r in boundary['session_records'] if r['state']=='closed')
            boundary['session_records'].insert(0,dict(revised,state='withdrawn',received=18,revision=1))
            boundary['known_through']=18
        if i==10 and track=='access':
            for r in boundary['session_records']:
                if r['session']=='branch':
                    r['parent']='leaf'
            # A cyclic chain must terminate without inventing a finding.
        if i==9 and track=='forecast':
            boundary['sales'].append(dict(boundary['sales'][0],units=None,revision=3,arrival=9))
            boundary['plans'][0]['as_of']=11
        if i==10 and track=='forecast':
            boundary['budget']=12+seed%3
            p=boundary['plans'][1]
            boundary['plans'].append(dict(p,id='Z1',weight=4,pack=3))
        if i==9 and track=='printflow':
            last=next(r for r in boundary['events'] if r['action']=='finished')
            boundary['events'].append(dict(last,revision=2,received=7,withdrawn=True))
            boundary['received_through']=7
        if i==10 and track=='printflow':
            boundary['printers'].append(dict(id='P3',modes=['Color']))
            boundary['jobs']+= [dict(boundary['jobs'][0],id='J0',mode='Color',queued=3)]
        if i==9 and track=='ledger':
            boundary['entries'].append(dict(boundary['entries'][0],posted=39,revision=3,kind='void'))
        if i==10 and track=='ledger':
            boundary['payouts'][0]['fee']=4+seed%7
        yield i, (a,b,variant,boundary)
    after=deepcopy(sample)
    if track=='access':
        after['session_records'].extend([
            dict(session='leaf',minute=20,order=1,state='open',parent='new'),
            dict(session='new',minute=2,order=1,state='open',parent='leaf')])
    if track=='forecast':
        old=after['plans'][0]
        after['plans'].append(dict(old,id='late-check',as_of=11,sku='Yam',pack=4,price=2,weight=3))
        after['budget']+=9
    if track=='printflow':
        after['as_of']=6
        after['printers'].append(dict(id='P3',modes=['Color']))
    if track=='ledger':
        after['payouts'][0]['close']=45
        after['payouts'][0]['fee']=5
    for key in ('reports','session_records','sales','events','entries','payouts'):
        if key in after:
            rng.shuffle(after[key])
    yield 11,(sample,after)

def evaluate(track, actual, expected, seed):
    results=[]
    flags={}
    for issue, cases in probe_cases(track,seed):
        correct=0
        for batch in cases:
            projection=PROJECTIONS[track][issue-1] if issue<=10 else None
            target=expected(deepcopy(batch))
            try:
                observed=actual(deepcopy(batch))
                if projection:
                    target=take(target,projection)
                    observed=take(observed,projection)
                correct+=int(observed==target)
            except Exception as exc:
                flags[issue]=type(exc).__name__
        results.append((correct,len(cases)))
    return results,flags

def grade(track, project, seed):
    expected=import_module('master.'+track).run
    sys.path.insert(0,str(project.resolve()))
    actual=import_module('engine').run
    results,flags=evaluate(track,actual,expected,seed)
    for i,(correct,total) in enumerate(results,1):
        label=f'Issue {i:02d}' if i<=10 else 'Combined'
        print(f'{label}  {correct}/{total}  '+('PASS' if correct==total else 'REVIEW')+
              (f' ({flags[i]})' if i in flags else ''))
    return results

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('track', choices=BUILDS)
    parser.add_argument('project',type=Path)
    parser.add_argument('seed',type=int)
    args=parser.parse_args()
    grade(args.track,args.project,args.seed)
