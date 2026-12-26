"""Backtest demand as it looked when each store made its order."""
from decimal import Decimal
from math import ceil

def observations(sample, sales):
    latest = {}
    for row in sales:
        if not sample['day']-7 <= row['day'] < sample['day']:
            continue
        if row['sku'] != sample['sku'] or row['store'] != sample['store']:
            continue
        if row['arrival'] > sample['as_of']:
            continue
        rank = row['arrival'], row['revision']
        if row['day'] not in latest or rank > latest[row['day']][0]:
            latest[row['day']] = rank, row['units']
    return sorted(units for _, units in latest.values() if units is not None)

def estimate(history, quantile):
    if not history:
        return 0
    position = ceil(Decimal(str(quantile))*len(history))-1
    return history[max(0,position)]

def allocate(rows, budget):
    # At each exact cost retain the best value and preferred allocation so far.
    # A later search considers all costs and prefers less spend on equal service.
    best = {0: (0, ())}
    for r in rows:
        current = {}
        for spent,(value, picks) in best.items():
            for units in range(0, r['request']+1, r['pack']):
                price = spent + units*r['price']
                if price > budget:
                    break
                service = r['weight']*min(r['shortage'], units)
                option = (value+service, picks+(units,))
                if price not in current or option > current[price]:
                    current[price] = option
        best = current
    return max(best.items(), key=lambda entry: (entry[1][0], -entry[0], entry[1][1]))[1][1]

def run(batch):
    scope = batch.get('store','All')
    candidates = [q for q in batch['plans'] if scope == 'All' or q['store'] == scope]
    rows = []
    for q in sorted(candidates, key=lambda p:p['id']):
        history = observations(q, batch['sales'])
        expected = estimate(history, batch.get('quantile',0.75))
        shortage = max(0,expected-q['on_hand'])
        request = ceil(shortage/q['pack'])*q['pack']
        rows.append(dict(id=q['id'], store=q['store'], item=q['sku'], history=len(history),
                    forecast=expected, shortage=shortage, request=request, pack=q['pack'],
                    price=q['price'], weight=q['weight'], actual=q.get('actual')))
    orders = allocate(rows,batch['budget'])
    for row, quantity in zip(rows, orders):
        row['order'] = quantity
    scored = [abs(r['forecast']-r['actual']) for r in rows if r['actual'] is not None]
    stats = {'Plans':len(rows),'Mean error':round(sum(scored)/len(scored),2) if scored else None,
             'Units to buy':sum(orders), 'Spend':sum(r['order']*r['price'] for r in rows)}
    keys = ('id','store','item','history','forecast','actual','shortage','request','order')
    view = [{k:r[k] for k in keys} for r in rows]
    export = [{k:r[k] for k in ('id','store','item','order')} for r in view if r['order']]
    return dict(rows=view, cards=stats, export=export)
