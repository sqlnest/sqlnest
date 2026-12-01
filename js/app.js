document.addEventListener('DOMContentLoaded', async () => {
  try {
    await DB.initDatabase();
    Editor.initEditor();
    Challenges.init();
    Progress.init();

    document.getElementById('run-btn').addEventListener('click', runQuery);
    document.getElementById('clear-btn').addEventListener('click', () => Editor.setQuery(''));
    document.getElementById('reset-btn').addEventListener('click', resetDatabase);

    const datasetSelect = document.getElementById('dataset-select');
    if (datasetSelect) {
      datasetSelect.addEventListener('change', async (e) => {
        await DB.loadDataset(e.target.value);
        Challenges.loadForDataset(e.target.value);
        renderSchema(e.target.value);
      });
    }

    renderSchema('ecommerce');
    Progress.updateStats();
    console.log('App ready');
  } catch (err) {
    console.error('Init failed:', err);
  }
});

async function runQuery() {
  const sql = Editor.getQuery();
  if (!sql) return;

  const db = DB.getDb();
  const resultsContainer = document.getElementById('results-table');
  const infoContainer = document.getElementById('results-info');
  const errorDisplay = document.getElementById('error-display');

  errorDisplay.classList.add('hidden');
  resultsContainer.innerHTML = '';
  infoContainer.textContent = '';

  const startTime = performance.now();

  try {
    const results = db.exec(sql);
    const elapsed = (performance.now() - startTime).toFixed(1);

    if (results.length === 0) {
      infoContainer.textContent = `Query executed in ${elapsed}ms. (No rows returned — this may be an INSERT/UPDATE/DELETE or empty result.)`;
      return;
    }

    const { columns, values } = results[0];
    infoContainer.textContent = `${values.length} row${values.length !== 1 ? 's' : ''} returned in ${elapsed}ms`;

    const table = document.createElement('table');
    const thead = document.createElement('thead');
    const headerRow = document.createElement('tr');
    columns.forEach(col => {
      const th = document.createElement('th');
      th.textContent = col;
      headerRow.appendChild(th);
    });
    thead.appendChild(headerRow);
    table.appendChild(thead);

    const tbody = document.createElement('tbody');
    const displayRows = values.slice(0, 500);
    displayRows.forEach(row => {
      const tr = document.createElement('tr');
      row.forEach(cell => {
        const td = document.createElement('td');
        td.textContent = cell === null ? 'NULL' : cell;
        if (cell === null) td.style.color = '#6c7086';
        tr.appendChild(td);
      });
      tbody.appendChild(tr);
    });
    table.appendChild(tbody);
    resultsContainer.appendChild(table);

    if (values.length > 500) {
      const note = document.createElement('p');
      note.textContent = `Showing first 500 of ${values.length} rows.`;
      note.style.color = '#a6adc8';
      note.style.fontSize = '12px';
      note.style.marginTop = '8px';
      resultsContainer.appendChild(note);
    }
  } catch (err) {
    errorDisplay.textContent = formatError(err.message);
    errorDisplay.classList.remove('hidden');
  }
}

function formatError(msg) {
  if (msg.includes('no such table')) {
    const match = msg.match(/no such table: (\w+)/);
    return `Table "${match?.[1]}" doesn't exist. Check the schema browser on the left.`;
  }
  if (msg.includes('no such column')) {
    const match = msg.match(/no such column: (\w+)/);
    return `Column "${match?.[1]}" doesn't exist. Check the table schema.`;
  }
  if (msg.includes('syntax error')) {
    return `SQL syntax error. Common issues: missing comma, unmatched quotes, or wrong keyword order. ${msg}`;
  }
  return msg;
}

async function resetDatabase() {
  const dataset = document.getElementById('dataset-select').value;
  await DB.loadDataset(dataset);
  const resultsContainer = document.getElementById('results-table');
  const infoContainer = document.getElementById('results-info');
  resultsContainer.innerHTML = '';
  infoContainer.textContent = 'Database reset.';
}

function renderSchema(datasetName) {
  const schema = DB.getSchema(datasetName);
  const container = document.getElementById('schema-browser');
  container.innerHTML = '';

  for (const [tableName, columns] of Object.entries(schema)) {
    const div = document.createElement('div');
    div.className = 'schema-table';
    div.innerHTML = `<h3>${tableName}</h3><ul>` +
      columns.map(c => `<li>${c.name} <span class="col-type">${c.type}${c.pk ? ' PK' : ''}${c.fk ? ' FK' : ''}</span></li>`).join('') +
      '</ul>';
    container.appendChild(div);
  }
}