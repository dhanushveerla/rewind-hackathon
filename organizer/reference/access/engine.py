from workflow import KIND_LABEL, record_history, review


def run(batch):
    history = record_history(batch)
    scope = batch.get('workspace', 'All')
    reports = [row for row in batch['reports'] if scope == 'All' or row['workspace'] == scope]
    rows = []
    for report in sorted(reports, key=lambda r: (-r['minute'], r['id'])):
        notes = review(report, history)
        rows.append(dict(id=report['id'], time=report['minute'], workspace=report['workspace'],
                         action=KIND_LABEL[report['kind']], result='Review' if notes else 'Clear',
                         evidence=' · '.join(notes) or '—'))
    count = sum(r['result'] == 'Review' for r in rows)
    export = [{k:v for k,v in r.items() if k != 'evidence'} for r in rows]
    return dict(rows=rows, cards=dict(Records=len(rows), Findings=count, Clear=len(rows)-count),
                export=export)
