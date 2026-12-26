"""Replay queue activity, then match waiting jobs to idle printers."""
from functools import lru_cache

def replay(batch):
    jobs = {j['id']:{**j,'state':'Waiting','attempt':'','printer':'','printed':0}
            for j in batch['jobs']}
    seen = set()
    available = {}
    for event in batch['events']:
        if event.get('received', 0) > batch.get('received_through', float('inf')):
            continue
        prior = available.get(event['id'])
        if prior is None or event.get('revision', 0) > prior.get('revision', 0):
            available[event['id']] = event
    events = sorted((e for e in available.values() if not e.get('withdrawn')),
                    key=lambda e: (e['tick'], e['sequence'], e['id']))
    for event in events:
        if event['tick'] > batch['as_of'] or event['id'] in seen:
            continue
        seen.add(event['id'])
        j = jobs[event['job']]
        action = event['action']
        if action == 'start' and j['state'] == 'Waiting':
            j.update(state='Printing', attempt=event['attempt'], printer=event['printer'])
        if action == 'cancel' and j['state'] in ('Waiting','Printing'):
            j.update(state='Cancelled', attempt='', printer='')
        if action in ('expired','finished') and j['state'] == 'Printing' and j['attempt'] == event['attempt']:
            if action == 'expired':
                j.update(state='Waiting', attempt='', printer='')
            else:
                j.update(state='Done', printed=j['pages'])
    return jobs

def schedule(jobs, printers):
    printers = tuple(printers)
    allowed = [tuple(i for i,p in enumerate(printers) if j['mode'] in p['modes']) for j in jobs]
    @lru_cache(None)
    def choose(pos, taken):
        if pos == len(jobs):
            return 0, ()
        result = None
        for p in (*allowed[pos], len(printers)):
            if p<len(printers) and taken&(1<<p):
                continue
            add = int(p<len(printers))
            count, choices = choose(pos+1, taken|(1<<p) if add else taken)
            candidate = count+add, (p,)+choices
            if result is None or (-candidate[0],candidate[1]) < (-result[0],result[1]):
                result = candidate
        return result
    if not printers or not jobs:
        return []
    _, positions = choose(0,0)
    return [dict(job=j['id'], printer=printers[p]['id'])
            for j,p in zip(jobs,positions) if p<len(printers)]
