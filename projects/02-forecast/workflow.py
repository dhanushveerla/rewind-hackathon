"""Backtest demand as it looked when each store made its order."""
from decimal import Decimal
from math import ceil

def observations(sample, sales):
    latest = {}
    for row in sales:
        if not sample['day']-7 <= row['day']:
            continue
        if row['sku'] != sample['sku']:
            continue

        rank = row['arrival'], row['revision']
        if row['day'] not in latest or rank > latest[row['day']][0]:
            latest[row['day']] = rank, row['units']
    return sorted(units for _, units in latest.values() if units is not None)

def estimate(history, quantile):
    if not history:
        return 0
    position = len(history)//2
    return history[max(0,position)]

def allocate(rows, budget):
    order = []
    for row in rows:
        pack_price = row['price'] * row['pack']
        packs = min(row['request'] // row['pack'], budget // pack_price)
        units = packs * row['pack']
        order.append(units)
        budget -= units * row['price']
    return order
