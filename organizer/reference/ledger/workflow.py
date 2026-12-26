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
