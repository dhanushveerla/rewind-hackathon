from workflow import source_rows, usable_entries, converted, fee_split


def run(batch):
    scope = batch.get('provider','All')
    rows = []
    allocation = []
    for payout in sorted(batch['payouts'],key=lambda p:(-p['close'],p['id'])):
        if scope not in ('All',payout['provider']):
            continue
        source = source_rows(batch, payout['close'])
        entries = [e for e in usable_entries(source)
                   if (e['provider'],e['batch']) == (payout['provider'],payout['id'])]
        amounts = {e['id']:converted(e,batch['rates']) for e in entries}
        fee = payout['fee']
        net = sum(amounts.values())-fee
        gap = payout['paid']-net
        rows.append(dict(id=payout['id'], provider=payout['provider'], close=payout['close'],
                        entries=len(entries), net=net, paid=payout['paid'], difference=gap,
                        state='Open' if gap else 'Matched'))
        shares = fee_split(fee, {k:v for k,v in amounts.items() if v>0})
        allocation.extend(dict(payout=payout['id'],entry=k,fee=v) for k,v in sorted(shares.items()))
    return dict(rows=rows,cards={'Batches':len(rows),'Unmatched':sum(r['state']=='Open' for r in rows),
                                'Net':sum(r['net'] for r in rows),'Difference':sum(r['difference'] for r in rows)},
                fees=allocation,export=[dict(r) for r in rows])
