'use strict';

const byId = id => document.getElementById(id);
const node = (tag, text, className) => {
  const el = document.createElement(tag);
  if (text !== undefined) el.textContent = text;
  if (className) el.className = className;
  return el;
};

let settings;
let input;
let result;
let checkpoint = null;
let activeSource = 'Practice dataset';
let activeKind = 'quick';
let latestRequest = 0;

const DEFAULT_LABELS = {
  id: 'ID',
  name: 'Job',
  time: 'Minute',
  minute: 'Minute',
  workspace: 'Workspace',
  actor_workspace: 'Actor workspace',
  action: 'Action',
  observed: 'Outcome',
  verification: 'Verification',
  approval: 'Approval',
  role: 'Role',
  result: 'Result',
  evidence: 'Evidence',
  session: 'Session',
  parent: 'Parent session',
  order: 'Order',
  sku: 'SKU',
  item: 'Item',
  store: 'Store',
  day: 'Day',
  as_of: 'As of day',
  arrival: 'Arrival day',
  revision: 'Revision',
  units: 'Units',
  on_hand: 'On hand',
  pack: 'Pack size',
  price: 'Unit price (¢)',
  weight: 'Weight',
  history: 'History days',
  forecast: 'Forecast',
  actual: 'Actual',
  shortage: 'Shortage',
  request: 'Requested',
  queued: 'Priority',
  pages: 'Pages',
  mode: 'Mode',
  modes: 'Supported modes',
  state: 'Status',
  printer: 'Printer',
  job: 'Job ID',
  tick: 'Tick',
  sequence: 'Sequence',
  attempt: 'Attempt',
  received: 'Received tick',
  withdrawn: 'Withdrawn',
  provider: 'Provider',
  batch: 'Batch',
  payout: 'Payout',
  entry: 'Entry ID',
  close: 'Close hour',
  entries: 'Entries',
  effective: 'Effective hour',
  posted: 'Posted hour',
  amount: 'Amount (minor)',
  currency: 'Currency',
  net: 'Net (¢)',
  paid: 'Paid (¢)',
  difference: 'Difference (¢)',
  fee: 'Fee (¢)'
};

const NUMERIC_COLUMNS = new Set([
  'time', 'minute', 'order', 'day', 'as_of', 'arrival', 'revision',
  'units', 'on_hand', 'pack', 'price', 'weight', 'history', 'forecast',
  'actual', 'shortage', 'request', 'queued', 'pages', 'tick', 'sequence',
  'received', 'close', 'entries', 'effective', 'posted', 'amount',
  'net', 'paid', 'difference', 'fee'
]);

const WRAP_COLUMNS = new Set(['evidence', 'name', 'modes']);

const titleCase = field =>
  (settings?.columnLabels?.[field]) ??
  DEFAULT_LABELS[field] ??
  field[0].toUpperCase() + field.slice(1).replaceAll('_', ' ');

const formatValue = value => {
  if (value === null || value === undefined || value === '') return '—';
  if (Array.isArray(value)) return value.length ? value.join(', ') : '—';
  if (typeof value === 'boolean') return value ? 'true' : 'false';
  if (typeof value === 'object') return JSON.stringify(value);
  return String(value);
};

const pillClass = value => {
  if (value === 'Clear' || value === 'Matched' || value === 'Done') return 'pill pill-ok';
  if (value === 'Review' || value === 'Open') return 'pill pill-warn';
  if (value === 'Printing') return 'pill pill-info';
  if (value === 'Cancelled') return 'pill pill-bad';
  if (value === 'Waiting') return 'pill pill-muted';
  return 'pill';
};

const json = data => JSON.stringify(data, null, 2);
const plural = (count, word) => `${count} ${count === 1 ? word : word + 's'}`;

function setBanner(text, tone = 'info') {
  const el = byId('message');
  el.textContent = text;
  el.hidden = !text;
  el.className = 'status-banner' + (tone === 'error' ? ' error' : tone === 'success' ? ' success' : '');
}

function setInlineFeedback(id, text, tone = 'info') {
  const el = byId(id);
  el.textContent = text;
  el.hidden = !text;
  el.className = 'inline-feedback' + (tone === 'error' ? ' error' : tone === 'success' ? ' success' : '');
}

function renderTable(id, rows, emptyText) {
  const tableEl = byId(id);
  const emptyEl = byId(id + '-empty');
  const box = tableEl.closest('.table-box');
  const keys = Array.from(new Set(rows.flatMap(Object.keys)));
  tableEl.replaceChildren();

  const hasRows = rows.length > 0 && keys.length > 0;
  if (box) box.hidden = !hasRows;
  emptyEl.hidden = hasRows;
  if (!hasRows) {
    emptyEl.textContent = emptyText;
    return;
  }

  const headRow = tableEl.createTHead().insertRow();
  for (const key of keys) {
    const th = node('th', titleCase(key));
    th.scope = 'col';
    if (NUMERIC_COLUMNS.has(key)) th.className = 'num-cell';
    headRow.append(th);
  }

  const body = tableEl.createTBody();
  for (const row of rows) {
    const tr = body.insertRow();
    for (const key of keys) {
      const td = tr.insertCell();
      const text = formatValue(row[key]);
      if (['result', 'state'].includes(key)) {
        td.append(node('span', text, pillClass(text)));
      } else {
        td.textContent = text;
        if (NUMERIC_COLUMNS.has(key)) td.className = 'num-cell';
        if (WRAP_COLUMNS.has(key)) td.className = 'wrap-cell';
      }
    }
  }
}

function updateDatasetButtons() {
  byId('quick').classList.toggle('is-active', activeKind === 'quick');
  byId('sample').classList.toggle('is-active', activeKind === 'sample');
}

function updateSourceOptions() {
  const select = byId('source-type');
  const previous = select.value;
  select.replaceChildren(
    ...settings.sources.map(([key, name]) => {
      const count = Array.isArray(input?.[key]) ? input[key].length : 0;
      return new Option(`${name} (${count})`, key);
    })
  );
  if (settings.sources.some(([key]) => key === previous)) {
    select.value = previous;
  }
}

function renderSourceTable() {
  if (!input) return;
  const select = byId('source-type');
  const key = select.value;
  const sourceEntry = settings.sources.find(([k]) => k === key);
  const label = sourceEntry ? sourceEntry[1] : key;
  const rows = Array.isArray(input[key]) ? input[key] : [];
  byId('source-summary').textContent = settings.sources
    .map(([k, name]) => `${name}: ${Array.isArray(input[k]) ? input[k].length : 0}`)
    .join(' · ');
  renderTable(
    'source',
    rows,
    `No ${label.toLowerCase()} records in this dataset. Load Full sample to inspect more records.`
  );
}

function syncControls() {
  const options =
    settings.choices ??
    Array.from(new Set((input[settings.options] ?? []).map(row => row[settings.field]))).sort();
  const chosen = input[settings.control] ?? 'All';
  const values = Array.from(new Set(['All', ...options, chosen]));
  byId('scope').replaceChildren(
    ...values.map(val => new Option(val === 'All' ? (settings.allLabel ?? 'All') : val, val))
  );
  byId('scope').value = chosen;

  if (settings.number) {
    const [key, , , ,] = settings.number;
    const val = input[key];
    byId('number').value = val ?? '';
    const unit = settings.numberUnit ?? '';
    byId('advanced-summary').textContent =
      val !== undefined && val !== null ? `Current: ${val}${unit}` : 'Not set';
  }
}

function draw() {
  byId('active-source').textContent = activeSource;
  updateDatasetButtons();

  const cards = Object.entries(result.cards).map(([name, value]) => {
    const box = node('div', undefined, 'card');
    const displayLabel = settings.cardLabels?.[name] ?? name;
    box.append(node('small', displayLabel), node('strong', formatValue(value)));
    return box;
  });
  byId('cards').replaceChildren(...cards);

  const chosen = input[settings.control] ?? 'All';
  const chosenText = chosen === 'All' ? (settings.allLabel ?? 'All') : chosen;
  byId('report-meta').textContent = `Showing ${plural(result.rows.length, 'row')} · ${settings.label}: ${chosenText}`;
  renderTable(
    'report',
    result.rows,
    settings.emptyReport ?? `No rows match ${settings.label.toLowerCase()} "${chosenText}".`
  );

  if (settings.secondary) {
    const rows = Array.isArray(result[settings.secondary[0]]) ? result[settings.secondary[0]] : [];
    renderTable(
      'support',
      rows,
      settings.emptySecondary ?? 'No rows to show for the current input.'
    );
  }

  updateSourceOptions();
  renderSourceTable();

  byId('edit').value = json(input);
  byId('output').textContent = json(result);
}

async function runInput(data, description, sourceName, kind, tone = 'success') {
  const sequence = ++latestRequest;
  try {
    const response = await fetch('/run', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    });
    let payload;
    try {
      payload = await response.json();
    } catch {
      throw new Error(`Unexpected response from server (HTTP ${response.status}).`);
    }
    if (sequence !== latestRequest) return null;
    if (!response.ok) throw new Error(payload.error || `Server rejected input (HTTP ${response.status}).`);

    input = data;
    result = payload;
    if (sourceName) activeSource = sourceName;
    if (kind) activeKind = kind;
    syncControls();
    draw();
    setBanner(description, tone);
    return payload;
  } catch (err) {
    if (sequence !== latestRequest) return null;
    const msg =
      err instanceof TypeError
        ? 'Could not reach the local server. Confirm python app.py (or py app.py) is still running in your terminal.'
        : `Could not run this input: ${err.message}`;
    setBanner(msg, 'error');
    return null;
  }
}

function downloadJson(filename, data) {
  const blob = new Blob([json(data) + '\n'], { type: 'application/json' });
  const link = node('a');
  link.href = URL.createObjectURL(blob);
  link.download = filename;
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
}

async function fetchJson(path) {
  const response = await fetch(path, { cache: 'no-store' });
  if (!response.ok) throw new Error(`Could not load ${path} (HTTP ${response.status}).`);
  return response.json();
}

async function openDataset(isPractice) {
  const path = isPractice ? '/quick.json' : '/sample.json';
  const label = isPractice ? 'Practice dataset' : 'Full sample';
  const kind = isPractice ? 'quick' : 'sample';
  try {
    const data = await fetchJson(path);
    await runInput(data, `${label} loaded.`, label, kind, 'success');
  } catch (err) {
    setBanner(`Could not open ${label}: ${err.message}`, 'error');
  }
}

async function applyNumberControl() {
  if (!settings.number || !input) return;
  const [key, caption, min, max] = settings.number;
  const field = byId('number');
  if (!field.checkValidity() || field.value === '') {
    const msg = `Enter a value for ${caption} between ${min} and ${max}.`;
    setInlineFeedback('number-feedback', msg, 'error');
    setBanner(msg, 'error');
    field.value = input[key] ?? '';
    return;
  }
  const nextVal = Number(field.value);
  const unit = settings.numberUnit ?? '';
  const payload = await runInput(
    { ...input, [key]: nextVal },
    `${caption} updated to ${nextVal}${unit}.`,
    null,
    null,
    'info'
  );
  if (payload) {
    setInlineFeedback('number-feedback', `Applied: ${caption} = ${nextVal}${unit}.`, 'success');
  } else {
    setInlineFeedback('number-feedback', byId('message').textContent, 'error');
  }
}

async function init() {
  settings = await fetchJson('/config.json');
  document.title = `${settings.title} · RE:WIND`;
  byId('domain').textContent = settings.domain;
  byId('title').textContent = settings.title;
  byId('purpose').textContent = settings.short;
  byId('scope-label').textContent = settings.label;
  byId('results-title').textContent = settings.resultsTitle ?? 'Results';
  byId('export').textContent = settings.exportLabel ?? 'Download report';

  if (settings.offlineBadge) {
    byId('offline-badge').textContent = settings.offlineBadge;
    byId('offline-badge').hidden = false;
  }
  if (settings.footerNote) {
    byId('footer-note').textContent = settings.footerNote;
  }

  if (settings.secondary) {
    byId('secondary').hidden = false;
    byId('secondary-title').textContent = settings.secondary[1];
    byId('secondary-note').textContent = settings.secondaryNote ?? '';
  }

  if (settings.number) {
    const [, caption, min, max, step] = settings.number;
    const field = byId('number');
    Object.assign(field, { min, max, step });
    byId('number-caption').textContent = caption;
    byId('number-label').hidden = false;
    byId('advanced-panel').hidden = false;
    byId('advanced-title').textContent = settings.advancedTitle ?? 'Advanced controls';
    byId('advanced-note').textContent = settings.advancedNote ?? '';

    field.onchange = applyNumberControl;
    field.onkeydown = event => {
      if (event.key === 'Enter') {
        event.preventDefault();
        applyNumberControl();
      }
    };
    byId('apply-number').onclick = applyNumberControl;
  }

  byId('source-type').onchange = renderSourceTable;

  byId('quick').onclick = () => openDataset(true);
  byId('sample').onclick = () => openDataset(false);

  byId('scope').onchange = () => {
    if (!input) return;
    const nextVal = byId('scope').value;
    const label = nextVal === 'All' ? (settings.allLabel ?? 'All') : nextVal;
    runInput(
      { ...input, [settings.control]: nextVal },
      `${settings.label} filter changed to ${label}.`,
      null,
      null,
      'info'
    );
  };

  byId('upload').onchange = async event => {
    const file = event.target.files[0];
    event.target.value = '';
    if (!file) return;
    if (file.size > 2_000_000) {
      setBanner('Choose a JSON file smaller than 2 MB.', 'error');
      return;
    }
    try {
      const parsed = JSON.parse(await file.text());
      await runInput(parsed, `Opened ${file.name}.`, file.name, 'upload', 'success');
    } catch (err) {
      setBanner(`Could not read ${file.name}: ${err.message}`, 'error');
    }
  };

  byId('apply').onclick = async () => {
    try {
      const parsed = JSON.parse(byId('edit').value);
      const payload = await runInput(parsed, 'Edited JSON applied.', 'Edited JSON', 'custom', 'success');
      setInlineFeedback(
        'editor-feedback',
        payload ? 'Edited JSON ran successfully.' : byId('message').textContent,
        payload ? 'success' : 'error'
      );
    } catch (err) {
      const msg = `Check the JSON syntax: ${err.message}`;
      setInlineFeedback('editor-feedback', msg, 'error');
      setBanner(msg, 'error');
    }
  };

  byId('pin').onclick = () => {
    if (!input) return;
    checkpoint = structuredClone(input);
    byId('restore').disabled = false;
    setInlineFeedback('editor-feedback', 'Checkpoint saved for this browser tab.', 'success');
    setBanner('Checkpoint saved. Restore it later to compare before and after code changes.', 'info');
  };

  byId('restore').onclick = async () => {
    if (!checkpoint) return;
    const payload = await runInput(
      structuredClone(checkpoint),
      'Checkpoint restored and re-run.',
      'Saved checkpoint',
      'custom',
      'info'
    );
    if (payload) setInlineFeedback('editor-feedback', 'Checkpoint restored and re-run.', 'success');
  };

  byId('export').onclick = () => {
    if (!result) return;
    const filename = settings.exportFile ?? `${settings.slug ?? 'rewind'}-report.json`;
    const exported = result.export ?? [];
    downloadJson(filename, exported);
    setBanner(`Downloaded ${filename} (${plural(exported.length, 'row')}).`, 'success');
  };

  byId('save-input').onclick = () => {
    if (!input) return;
    const filename = `${settings.slug ?? 'rewind'}-input.json`;
    downloadJson(filename, input);
    setInlineFeedback('editor-feedback', `Downloaded ${filename}.`, 'success');
  };

  byId('copy-output').onclick = async () => {
    if (!result) return;
    try {
      await navigator.clipboard.writeText(json(result));
      setInlineFeedback('editor-feedback', 'Output JSON copied to clipboard.', 'success');
    } catch {
      setInlineFeedback('editor-feedback', 'Clipboard unavailable. Select and copy text from the Output JSON box.', 'error');
    }
  };

  await openDataset(true);
}

init().catch(err => setBanner(`Could not initialize workspace: ${err.message}`, 'error'));
