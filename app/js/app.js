document.addEventListener('DOMContentLoaded', async () => {
  try {
    await DB.initDatabase();
    Editor.initEditor();
    Challenges.init();
    Progress.init();

    document.getElementById('run-btn').addEventListener('click', runQuery);
    document.getElementById('clear-btn').addEventListener('click', () => Editor.setQuery(''));
    document.getElementById('reset-btn').addEventListener('click', resetDatabase);

    // Small screens: panels are stacked, so jump between the lists and the challenge
    document.getElementById('jump-btn').addEventListener('click', () => {
      document.getElementById('sidebar').scrollIntoView({ behavior: 'smooth' });
    });
    document.getElementById('challenge-list').addEventListener('click', (e) => {
      if (e.target.closest('.challenge-item') && window.matchMedia('(max-width: 900px)').matches) {
        document.getElementById('challenge-panel').scrollIntoView({ behavior: 'smooth' });
      }
    });

    const datasetSelect = document.getElementById('dataset-select');
    if (datasetSelect) {
      let currentDataset = 'ecommerce';
      datasetSelect.value = currentDataset; // some browsers restore the old choice on refresh
      datasetSelect.addEventListener('change', async () => {
        const dataset = datasetSelect.value;
        const errorDisplay = document.getElementById('error-display');
        datasetSelect.disabled = true; // one switch at a time
        errorDisplay.classList.add('hidden');
        try {
          await DB.loadDataset(dataset);
          currentDataset = dataset;
          Challenges.closeChallenge();
          Editor.setQuery('');
          document.getElementById('results-table').innerHTML = '';
          document.getElementById('results-info').textContent = '';
          renderSchema(dataset);
          await Challenges.loadForDataset(dataset);
        } catch (err) {
          console.error('Dataset switch failed:', err);
          datasetSelect.value = currentDataset;
          errorDisplay.textContent = "That dataset couldn't load. Check your internet connection, then try again.";
          errorDisplay.classList.remove('hidden');
        } finally {
          datasetSelect.disabled = false;
        }
      });
    }

    renderSchema('ecommerce');
    Progress.updateStats();
    console.log('App ready');
  } catch (err) {
    console.error('Init failed:', err);
    const errorDisplay = document.getElementById('error-display');
    errorDisplay.textContent = "The practice tool couldn't load. Check your internet connection, then refresh the page.";
    errorDisplay.classList.remove('hidden');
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
  const db = DB.getDb();
  const container = document.getElementById('schema-browser');
  container.innerHTML = '';

  for (const [tableName, columns] of Object.entries(schema)) {
    // Get row count
    let rowCount = '';
    try {
      const result = db.exec(`SELECT COUNT(*) FROM ${tableName}`);
      if (result.length > 0) {
        rowCount = result[0].values[0][0].toLocaleString();
      }
    } catch (e) {
      rowCount = '?';
    }

    const tableDiv = document.createElement('div');
    tableDiv.className = 'schema-table';

    // Table header (clickable to expand/collapse + click to insert)
    const header = document.createElement('div');
    header.className = 'schema-table-header';
    header.innerHTML = `
      <span class="schema-toggle">▶</span>
      <span class="schema-table-name" title="Click to insert into editor">${tableName}</span>
      <span class="schema-row-count">${rowCount} rows</span>
    `;
    tableDiv.appendChild(header);

    // Column list (hidden by default)
    const colList = document.createElement('ul');
    colList.className = 'schema-columns hidden';
    columns.forEach(c => {
      const li = document.createElement('li');
      li.className = 'schema-column';
      li.innerHTML = `
        <span class="schema-col-name" title="Click to insert into editor">${c.name}</span>
        <span class="col-type">${c.type}${c.pk ? ' PK' : ''}${c.fk ? ' FK→' + c.fk.split('.')[0] : ''}</span>
      `;
      // Click column name → insert into editor
      li.querySelector('.schema-col-name').addEventListener('click', (e) => {
        e.stopPropagation();
        insertIntoEditor(c.name);
      });
      colList.appendChild(li);
    });
    tableDiv.appendChild(colList);

    // Toggle expand/collapse
    header.addEventListener('click', (e) => {
      if (e.target.classList.contains('schema-table-name')) {
        // Click on table name → insert into editor
        insertIntoEditor(tableName);
      } else {
        // Click elsewhere on header → toggle
        const toggle = header.querySelector('.schema-toggle');
        const isHidden = colList.classList.contains('hidden');
        colList.classList.toggle('hidden');
        toggle.textContent = isHidden ? '▼' : '▶';
      }
    });

    container.appendChild(tableDiv);
  }
}

function insertIntoEditor(text) {
  if (window.Editor && window.Editor.insertText) {
    Editor.insertText(text);
  } else {
    const current = Editor.getQuery();
    Editor.setQuery(current + (current ? ' ' : '') + text);
  }
}