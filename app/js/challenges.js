let challenges = [];
let currentChallenge = null;
let hintIndex = 0;

function init() {
  loadForDataset('ecommerce');

  document.getElementById('hint-btn').addEventListener('click', showNextHint);
  document.getElementById('check-btn').addEventListener('click', checkAnswer);
  document.getElementById('expected-btn').addEventListener('click', showExpectedOutput);
  document.getElementById('solution-btn').addEventListener('click', showSolution);
}

async function loadForDataset(datasetName) {
  try {
    const response = await fetch(`challenges/${datasetName}.json`);
    if (!response.ok) throw new Error('Failed to load challenges');
    challenges = await response.json();
    Progress.setChallenges(challenges);
    renderChallengeList();
    Progress.updateStats();
  } catch (err) {
    console.error('Failed to load challenges:', err);
    challenges = [];
    Progress.setChallenges(challenges);
    renderChallengeList();
    Progress.updateStats();
  }
}

function renderChallengeList() {
  const container = document.getElementById('challenge-list');
  container.innerHTML = '';

  challenges.forEach(ch => {
    const div = document.createElement('div');
    div.className = 'challenge-item';
    div.dataset.id = ch.id;
    if (Progress.isCompleted(ch.id)) div.classList.add('completed');
    div.innerHTML = `<span class="difficulty ${ch.difficulty}">${ch.difficulty[0].toUpperCase()}</span>${ch.title}`;
    div.addEventListener('click', () => selectChallenge(ch, div));
    container.appendChild(div);
  });
}

function closeChallenge() {
  currentChallenge = null;
  document.getElementById('challenge-panel').classList.add('hidden');
}

function selectChallenge(ch, element) {
  currentChallenge = ch;
  hintIndex = 0;

  document.querySelectorAll('.challenge-item').forEach(el => el.classList.remove('active'));
  if (element) element.classList.add('active');

  document.getElementById('challenge-panel').classList.remove('hidden');
  document.getElementById('challenge-title').textContent = ch.title;
  document.getElementById('challenge-question').textContent = ch.question;
  document.getElementById('hint-display').innerHTML = '';
  document.getElementById('feedback-display').innerHTML = '';
  document.getElementById('feedback-display').className = '';

  Editor.setQuery('');
}

function showNextHint() {
  if (!currentChallenge) return;
  const hints = currentChallenge.hints;

  if (hintIndex < hints.length) {
    const hintDiv = document.getElementById('hint-display');
    const newHint = document.createElement('div');
    newHint.innerHTML = `<strong>Hint ${hintIndex + 1}:</strong> ${hints[hintIndex]}`;
    hintDiv.appendChild(newHint);
    hintIndex++;
  } else {
    const hintDiv = document.getElementById('hint-display');
    if (!hintDiv.querySelector('.no-more')) {
      const msg = document.createElement('p');
      msg.className = 'no-more';
      msg.style.color = '#a6adc8';
      msg.style.fontStyle = 'italic';
      msg.style.marginTop = '8px';
      msg.textContent = 'No more hints. Try "Show Expected Output" to see what the result should look like.';
      hintDiv.appendChild(msg);
    }
  }
}

function showExpectedOutput() {
  if (!currentChallenge) return;

  const db = DB.getDb();
  try {
    const results = db.exec(currentChallenge.validationQuery);
    if (results.length === 0) return;

    const { columns, values } = results[0];
    const container = document.getElementById('feedback-display');
    container.className = '';
    container.innerHTML = '<strong>Expected output:</strong>';

    const table = document.createElement('table');
    const thead = document.createElement('tr');
    columns.forEach(col => {
      const th = document.createElement('th');
      th.textContent = col;
      thead.appendChild(th);
    });
    table.appendChild(thead);

    values.slice(0, 15).forEach(row => {
      const tr = document.createElement('tr');
      row.forEach(cell => {
        const td = document.createElement('td');
        td.textContent = cell === null ? 'NULL' : cell;
        tr.appendChild(td);
      });
      table.appendChild(tr);
    });
    container.appendChild(table);

    if (values.length > 15) {
      const note = document.createElement('p');
      note.textContent = `... and ${values.length - 15} more rows`;
      note.style.fontSize = '12px';
      note.style.color = '#a6adc8';
      note.style.marginTop = '4px';
      container.appendChild(note);
    }
  } catch (err) {
    console.error('Validation query failed:', err);
  }
}

function checkAnswer() {
  if (!currentChallenge) return;

  const userSql = Editor.getQuery();
  if (!userSql) {
    showFeedback('Please write a query first.', 'wrong');
    return;
  }

  const db = DB.getDb();
  try {
    const userResults = db.exec(userSql);
    const expectedResults = db.exec(currentChallenge.validationQuery);

    if (userResults.length === 0 && expectedResults.length === 0) {
      showFeedback('✅ Correct! (No rows returned — matches expected.)', 'correct');
      Progress.markComplete(currentChallenge.id);
      return;
    }

    if (userResults.length === 0 || expectedResults.length === 0) {
      showFeedback('❌ Your query returned no rows, but the expected result has rows. Check your WHERE clause or JOIN conditions.', 'wrong');
      return;
    }

    const userCols = userResults[0].columns;
    const expectedCols = expectedResults[0].columns;
    const userVals = userResults[0].values;
    const expectedVals = expectedResults[0].values;

    if (userCols.length !== expectedCols.length) {
      showFeedback(`❌ Column count mismatch: you returned ${userCols.length} columns, expected ${expectedCols.length}. Hint: check your SELECT clause.`, 'wrong');
      return;
    }

    if (userVals.length !== expectedVals.length) {
      showFeedback(`❌ Row count mismatch: you got ${userVals.length} rows, expected ${expectedVals.length}. Check your WHERE, JOIN, or LIMIT.`, 'wrong');
      return;
    }

    const normalize = (vals) => vals.map(row => row.map(c => c === null ? '__NULL__' : String(c))).sort().join('|');
    const userNorm = normalize(userVals);
    const expectedNorm = normalize(expectedVals);

    if (userNorm === expectedNorm) {
      showFeedback('✅ Correct! Great job.', 'correct');
      Progress.markComplete(currentChallenge.id);
    } else {
      showFeedback('🤔 Close, but the values don\'t match exactly. Check your column order, filters, or aggregation logic. Try "Show Expected Output" to compare.', 'close');
    }
  } catch (err) {
    showFeedback(`❌ SQL Error: ${formatError(err.message)}`, 'wrong');
  }
}

function showFeedback(message, type) {
  const feedback = document.getElementById('feedback-display');
  feedback.textContent = message;
  feedback.className = type;
}

function showSolution() {
  if (!currentChallenge) return;

  const confirmed = confirm('Are you sure? Try the hints first — you learn more by struggling a bit. Show solution anyway?');
  if (!confirmed) return;

  Editor.setQuery(currentChallenge.validationQuery);
  showFeedback('Solution loaded into editor. Study it, then try writing your own version from scratch.', 'close');
}

function formatError(msg) {
  if (msg.includes('no such table')) {
    const match = msg.match(/no such table: (\w+)/);
    return `Table "${match?.[1]}" doesn't exist. Check the schema browser.`;
  }
  if (msg.includes('no such column')) {
    const match = msg.match(/no such column: (\w+)/);
    return `Column "${match?.[1]}" doesn't exist. Check the table schema.`;
  }
  if (msg.includes('syntax error')) {
    return `SQL syntax error. Common issues: missing comma, unmatched quotes, wrong keyword order. ${msg}`;
  }
  return msg;
}

window.Challenges = { init, loadForDataset, closeChallenge };