let progressChallenges = [];

function init() {
  const saved = JSON.parse(localStorage.getItem('sql-practice-progress') || '{}');
  console.log('Loaded progress:', Object.keys(saved).length, 'challenges completed');
}

function markComplete(challengeId) {
  const saved = JSON.parse(localStorage.getItem('sql-practice-progress') || '{}');
  saved[challengeId] = { completed: true, date: new Date().toISOString() };
  localStorage.setItem('sql-practice-progress', JSON.stringify(saved));

  const item = document.querySelector(`.challenge-item[data-id="${challengeId}"]`);
  if (item) item.classList.add('completed');
  updateStats();
}

function isCompleted(challengeId) {
  const saved = JSON.parse(localStorage.getItem('sql-practice-progress') || '{}');
  return !!saved[challengeId]?.completed;
}

function updateStats() {
  const saved = JSON.parse(localStorage.getItem('sql-practice-progress') || '{}');
  const completed = progressChallenges.filter(c => saved[c.id]?.completed).length; // this dataset only
  const total = progressChallenges.length || 0;
  const pct = total > 0 ? Math.round((completed / total) * 100) : 0;

  const statsEl = document.getElementById('progress-stats');
  if (statsEl) {
    statsEl.innerHTML = `
      <strong>Progress</strong>
      <div>${completed} / ${total} challenges completed (${pct}%)</div>
      <div class="bar"><div class="bar-fill" style="width: ${pct}%"></div></div>
    `;
  }
}

window.Progress = { init, markComplete, isCompleted, updateStats, setChallenges: (c) => { progressChallenges = c; } };