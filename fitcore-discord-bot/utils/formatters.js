/**
 * Parse a set line like "100x5" or "60x5w" (warmup).
 * Returns { weight, reps, isWarmup } or throws a descriptive error string.
 */
function parseSetLine(line, lineNumber) {
  const trimmed = line.trim();
  if (!trimmed) return null; // skip blank lines

  // Accept: 100x5, 100 x 5, 102.5x5, 60x5w, 60x5W
  const match = trimmed.match(/^(\d+(?:\.\d+)?)\s*[xX]\s*(\d+)\s*(w)?$/i);
  if (!match) {
    throw `Line ${lineNumber}: couldn't parse — use format \`100x5\` or \`60x5w\` for warmups`;
  }

  const weight = parseFloat(match[1]);
  const reps = parseInt(match[2], 10);
  const isWarmup = Boolean(match[3]);

  if (weight <= 0) throw `Line ${lineNumber}: weight must be greater than 0`;
  if (reps <= 0) throw `Line ${lineNumber}: reps must be a whole number greater than 0`;

  return { weight_kg: weight, reps_actual: reps, isWarmup };
}

/**
 * Parse all set lines from modal textarea input.
 * Returns array of set objects ready for the API.
 */
function parseSetLines(text) {
  const lines = text.split('\n');
  const sets = [];
  let setNumber = 1;

  for (let i = 0; i < lines.length; i++) {
    const parsed = parseSetLine(lines[i], i + 1);
    if (parsed === null) continue; // blank line

    sets.push({
      set_number: setNumber++,
      set_type: parsed.isWarmup ? 'warmup' : 'working',
      weight_kg: parsed.weight_kg,
      reps_actual: parsed.reps_actual,
    });
  }

  if (sets.length === 0) throw 'Please enter at least one set';
  if (sets.length > 20) throw 'Maximum 20 sets per exercise';

  return sets;
}

function calculateVolume(sets) {
  return sets
    .filter(s => s.set_type === 'working')
    .reduce((sum, s) => sum + (s.weight_kg * (s.reps_actual || 0)), 0);
}

function formatWeight(kg) {
  return Number.isInteger(kg) ? `${kg}kg` : `${kg}kg`;
}

function formatVolume(kg) {
  return `${Math.round(kg).toLocaleString()}kg`;
}

/**
 * Returns trend string from array of weight entries (newest first).
 * e.g. "↑ +0.4kg" or "↓ -0.8kg" or "—"
 */
function formatTrend(entries) {
  if (!entries || entries.length < 2) return '—';
  const latest = entries[0].weight_kg;
  const previous = entries[1].weight_kg;
  const delta = latest - previous;
  if (delta === 0) return '→ no change';
  const arrow = delta > 0 ? '↑' : '↓';
  return `${arrow} ${delta > 0 ? '+' : ''}${delta.toFixed(1)}kg`;
}

/** Returns Monday of the current week as YYYY-MM-DD */
function getWeekStart(d = new Date()) {
  const date = new Date(d);
  const day = date.getDay();
  const diff = (day === 0 ? -6 : 1 - day);
  date.setDate(date.getDate() + diff);
  return date.toISOString().split('T')[0];
}

/** Returns week label like "23–29 March 2026" */
function getWeekLabel(weekStart) {
  const start = new Date(weekStart);
  const end = new Date(weekStart);
  end.setDate(end.getDate() + 6);
  const opts = { day: 'numeric', month: 'long' };
  const startStr = start.toLocaleDateString('en-GB', opts);
  const endStr = end.toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' });
  return `${startStr}–${endStr}`;
}

function medalEmoji(rank) {
  if (rank === 1) return '🥇';
  if (rank === 2) return '🥈';
  if (rank === 3) return '🥉';
  return `${rank}.`;
}

function todayIso() {
  return new Date().toISOString().split('T')[0];
}

/** Simple text progress bar: [██████░░░░░░] 1240/2800 */
function progressBar(current, target, width = 20) {
  if (!target || target <= 0) return `${Math.round(current)} kcal`;
  const pct = Math.min(current / target, 1);
  const filled = Math.round(pct * width);
  const bar = '█'.repeat(filled) + '░'.repeat(width - filled);
  return `[${bar}] ${Math.round(current)}/${Math.round(target)}`;
}

module.exports = {
  parseSetLine,
  parseSetLines,
  calculateVolume,
  formatWeight,
  formatVolume,
  formatTrend,
  getWeekStart,
  getWeekLabel,
  medalEmoji,
  todayIso,
  progressBar,
};
