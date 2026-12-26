"""Replay queue activity, then match waiting jobs to idle printers."""
from functools import lru_cache

def replay(batch):
    jobs = {j['id']:{**j,'state':'Waiting','attempt':'','printer':'','printed':0}
            for j in batch['jobs']}
    seen = set()
    events = batch['events']
    for event in events:
        if event['id'] in seen:
            continue
        seen.add(event['id'])
        j = jobs[event['job']]
        action = event['action']
        if action == 'start' and j['state'] in ('Waiting','Cancelled'):
            j.update(state='Printing', attempt=event['attempt'], printer=event['printer'])
        if action == 'cancel' and j['state'] in ('Waiting','Printing'):
            j.update(state='Cancelled', attempt='', printer='')
        if action in ('expired','finished') and j['state'] == 'Printing':
            if action == 'expired':
                j.update(state='Waiting', attempt='', printer='')
            else:
                j.update(state='Done', printed=j['pages'])
    return jobs

def schedule(jobs, printers):
    unused = list(printers)
    assignments = []
    for job in jobs:
        for printer in unused:
            if printer['modes']:
                assignments.append(dict(job=job['id'], printer=printer['id']))
                unused.remove(printer)
                break
    return assignments
