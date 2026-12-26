from workflow import observations, estimate, allocate, ceil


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
