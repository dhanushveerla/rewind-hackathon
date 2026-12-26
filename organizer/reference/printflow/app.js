const byId = id => document.getElementById(id);
const node = (tag, text) => {
  const element = document.createElement(tag);
  if (text !== undefined) element.textContent = text;
  return element;
};
let settings, input, result, checkpoint, latest = 0;
const labels = {
  id:'ID', sku:'SKU', actor_workspace:'Actor workspace', as_of:'Known through',
  effective:'Effective hour', posted:'Posted hour', difference:'Difference (¢)',
  paid:'Paid (¢)', net:'Net (¢)', fee:'Fee (¢)'
};
const titleCase = field => labels[field] ?? field[0].toUpperCase() + field.slice(1).replaceAll('_',' ');
const display = value => value === null || value === undefined || value === '' ? '—' : value;
const json = data => JSON.stringify(data, null, 2);

function table(id, rows) {
  const table = byId(id);
  const keys = Array.from(new Set(rows.flatMap(Object.keys)));
  table.replaceChildren();
  byId(id+'-empty').hidden = rows.length > 0;
  if (!keys.length) return;
  const header = table.createTHead().insertRow();
  for (const key of keys) {
    const cell = node('th', titleCase(key));
    cell.scope = 'col';
    header.append(cell);
  }
  const body = table.createTBody();
  for (const row of rows) {
    const line = body.insertRow();
    for (const key of keys) {
      const cell = line.insertCell();
      const value = display(row[key]);
      if (['result','state'].includes(key)) {
        const pill = node('span', value);
        pill.className = 'pill ' + (['Review','Open'].includes(value) ? 'review' : 'clear');
        cell.append(pill);
      } else {
        cell.textContent = typeof value === 'object' ? JSON.stringify(value) : value;
      }
    }
  }
}

function message(text, error = false) {
  byId('message').textContent = text;
  byId('message').classList.toggle('error', error);
}

function controls() {
  const options = settings.choices ?? Array.from(new Set(input[settings.options].map(row => row[settings.field]))).sort();
  const chosen = input[settings.control] ?? 'All';
  byId('scope').replaceChildren(...Array.from(new Set(['All', ...options, chosen])).map(name => new Option(name,name)));
  byId('scope').value = chosen;
  if (settings.number) byId('number').value = input[settings.number[0]];
}
function draw() {
  const cards = Object.entries(result.cards).map(([name,value]) => {
    const box = node('div');
    box.className = 'card';
    box.append(node('small',name), node('strong',display(value)));
    return box;
  });
  byId('cards').replaceChildren(...cards);
  table('report',result.rows);
  table('source',input[byId('source-type').value]);
  if (settings.secondary) table('support', result[settings.secondary[0]]);
  byId('edit').value = json(input);
  byId('output').textContent = json(result);
}

async function run(data, description) {
  const sequence = ++latest;
  try {
    const response = await fetch('/run', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(data)});
    const payload = await response.json();
    if (sequence !== latest) return;
    if (!response.ok) throw Error(payload.error);
    input = data;
    result = payload;
    controls();
    draw();
    message(description);
  } catch (err) {
    if (sequence === latest) message('Could not run this input. ' + err.message, true);
  }
}

function download(name, data) {
  const link = node('a');
  link.href = URL.createObjectURL(new Blob([json(data)+'\n'], {type:'application/json'}));
  link.download = name + '.json';
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href),1000);
}

async function resource(path) {
  const response = await fetch(path);
  if (!response.ok) throw Error('Could not open ' + path);
  return response.json();
}
async function openSample(short) {
  try {
    await run(await resource(short ? '/quick.json' : '/sample.json'),short ? 'Quick example loaded' : 'Full sample loaded');
  } catch (err) { message(err.message,true); }
}

async function init() {
  settings = await resource('/config.json');
  document.title = settings.title + ' · RE:WIND';
  for (const [id,text] of Object.entries({
    domain:settings.domain,title:settings.title,purpose:settings.short,
    walkthrough:settings.beginner,expectation:settings.expected,'scope-label':settings.label
  })) byId(id).textContent = text;
  byId('source-type').replaceChildren(...settings.sources.map(([key,name]) => new Option(name,key)));
  byId('source-type').onchange = () => table('source',input[byId('source-type').value]);
  if (settings.secondary) {
    byId('secondary').hidden = false;
    byId('secondary-title').textContent = settings.secondary[1];
  }
  if (settings.number) {
    const [key,caption,min,max,step] = settings.number;
    const field = byId('number');
    Object.assign(field,{min,max,step});
    byId('number-caption').textContent = caption;
    byId('number-label').hidden = false;
    field.onchange = () => {
      if (!field.checkValidity() || field.value === '') {
        message('Choose a value from ' + min + ' to ' + max + '.',true);
        field.value = input[key];
        return;
      }
      run({...input,[key]:Number(field.value)}, 'Results updated');
    };
  }
  byId('quick').onclick = () => openSample(true);
  byId('sample').onclick = () => openSample(false);
  byId('scope').onchange = () => run({...input,[settings.control]:byId('scope').value},'Results updated');
  byId('upload').onchange = async event => {
    try {
      const file = event.target.files[0];
      if (file) await run(JSON.parse(await file.text()),'Opened '+file.name);
    } catch (err) { message('Could not read this JSON file. '+err.message,true); }
    event.target.value = '';
  };
  byId('apply').onclick = () => {
    try { run(JSON.parse(byId('edit').value),'Edited input applied'); }
    catch (err) { message('Check the JSON. '+err.message,true); }
  };
  byId('pin').onclick = () => {
    checkpoint = structuredClone(input);
    byId('restore').disabled = false;
    message('Checkpoint saved for this tab');
  };
  byId('restore').onclick = () => run(structuredClone(checkpoint),'Checkpoint restored');
  byId('export').onclick = () => { if (result) download('report',result.export); };
  byId('save-input').onclick = () => { if (input) download('input',input); };
  await openSample(true);
}
init().catch(err => message(err.message,true));
