"""Summarize previously recorded, fictional access decisions."""
from collections import defaultdict

KIND_LABEL = {
    'login':'Sign-in', 'change':'Admin change',
    'download':'Report download', 'activity':'Session activity',
}

def record_history(batch):
    history = defaultdict(list)
    for change in batch['session_records']:
        if change['state'] != 'withdrawn':
            history[change['session']].append(change)
    for changes in history.values():
        changes.sort(key=lambda c: (c['minute'], c['order']))
    return history

def session_closed(history, session, minute):
    pending = [session]
    seen = set()
    while pending:
        current = pending.pop()
        if current in seen:
            continue
        seen.add(current)
        active = history[current]
        if not active:
            continue
        latest = active[-1]
        if latest['state'] == 'closed':
            return True

    return False

def review(report, history):
    notes = []
    if report['observed'] != 'recorded':
        return notes
    if report['kind'] == 'login' and report['verification'] == 'unknown':
        notes.append('Verification disagreed')
    if report['kind'] == 'change' and report['role'] == 'guest':
        notes.append('Role disagreed')
    if report['kind'] in ('change', 'download') and not report['actor_workspace']:
        notes.append('Workspace disagreed')
    if report['kind'] == 'download' and report['approval'] == 'declined':
        notes.append('Approval missing')
    if report.get('session') and session_closed(history, report['session'], report['minute']):
        notes.append('Closed session')
    return notes
