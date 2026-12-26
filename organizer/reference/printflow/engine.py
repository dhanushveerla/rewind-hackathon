from workflow import replay, schedule


def run(batch):
    jobs = sorted(replay(batch).values(), key=lambda j:(j['queued'],j['id']))
    busy = {j['printer'] for j in jobs if j['state']=='Printing'}
    printers = sorted((p for p in batch['printers'] if p['id'] not in busy),key=lambda p:p['id'])
    waiting = [j for j in jobs if j['state']=='Waiting']
    plan = schedule(waiting,printers)
    focus = batch.get('status','All')
    rows = [dict(id=j['id'], name=j['name'], queued=j['queued'], pages=j['pages'], mode=j['mode'],
                 state=j['state'], printer=j['printer'] or '—')
            for j in jobs if focus in ('All',j['state'])]
    cards = {'Waiting':len(waiting), 'Printing':sum(j['state']=='Printing' for j in jobs),
             'Printed pages':sum(j['printed'] for j in jobs), 'Assignments':len(plan)}
    return dict(rows=rows, cards=cards, plan=plan,
                export=[dict(id=r['id'], state=r['state'], printer=r['printer']) for r in rows])
