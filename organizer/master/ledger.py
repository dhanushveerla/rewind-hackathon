"""Fit payment entries to provider batches and explain the difference."""
from collections import defaultdict
from fractions import Fraction

def source_rows(batch, cutoff):
    latest = {}
    for entry in batch['entries']:
        if entry['posted'] > cutoff:
            continue
        prior = latest.get(entry['id'])
        if prior is None or (entry['posted'],entry['revision']) > (prior['posted'],prior['revision']):
            latest[entry['id']] = entry
    return sorted((entry for entry in latest.values()
                   if entry['effective'] <= cutoff and entry['kind'] != 'void'),
                  key=lambda e:(e['effective'], e['id']))

def usable_entries(rows):
    remaining = {}
    for row in rows:
        ref = row['id']
        if row['kind'] == 'sale':
            remaining[ref] = (row['amount'],row['currency'])
            yield row
        elif row['kind'] == 'refund':
            parent = row['parent']
            balance, currency = remaining.get(parent, (0,None))
            if row['currency'] == currency and row['amount'] <= balance:
                remaining[parent] = balance-row['amount'],currency
                yield row

def converted(row, rates):
    rate = rates[row['currency']][str(row['effective']//24)]
    exact = Fraction(row['amount']*rate[0],rate[1])
    units = (2*exact.numerator+exact.denominator)//(2*exact.denominator)
    return units if row['kind']=='sale' else -units

def fee_split(fee, sales):
    denom = sum(sales.values())
    if not denom:
        return {}
    exact = {ref:Fraction(fee*amount,denom) for ref,amount in sales.items()}
    base = {ref:x.numerator//x.denominator for ref,x in exact.items()}
    order = sorted(exact, key=lambda k:(-(exact[k]-base[k]),k))
    for key in order[:fee-sum(base.values())]:
        base[key] += 1
    return base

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
