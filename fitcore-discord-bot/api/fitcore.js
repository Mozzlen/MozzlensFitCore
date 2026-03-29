const axios = require('axios');
require('dotenv').config();

const client = axios.create({
  baseURL: process.env.FITCORE_API_BASE_URL,
  headers: { 'X-Bot-Secret': process.env.FITCORE_BOT_SECRET },
  timeout: 10000,
});

const quickClient = axios.create({
  baseURL: process.env.FITCORE_API_BASE_URL,
  headers: { 'X-Bot-Secret': process.env.FITCORE_BOT_SECRET },
  timeout: 2500, // tight timeout for autocomplete
});

function getData(response) {
  return response.data.data;
}

// ── Identity ──────────────────────────────────────────────────────────────────

async function resolveUser(discordUserId) {
  try {
    const res = await client.get('/discord/resolve', { params: { discord_user_id: discordUserId } });
    return getData(res).fitcore_user_id;
  } catch (err) {
    if (err.response?.status === 404) return null;
    throw err;
  }
}

async function createPendingLink(discordUserId) {
  const res = await client.post('/discord/link/pending', null, {
    params: { discord_user_id: discordUserId },
  });
  return getData(res);
}

async function deleteLink(discordUserId) {
  await client.delete('/discord/link', { params: { discord_user_id: discordUserId } });
}

// ── Workouts ──────────────────────────────────────────────────────────────────

async function createWorkout(fitcoreUserId, data) {
  const res = await client.post(`/users/${fitcoreUserId}/workouts`, data);
  return getData(res);
}

async function updateWorkout(fitcoreUserId, workoutId, data) {
  const res = await client.patch(`/users/${fitcoreUserId}/workouts/${workoutId}`, data);
  return getData(res);
}

async function getPersonalBest(fitcoreUserId, exerciseId) {
  try {
    const res = await client.get(`/users/${fitcoreUserId}/workouts/pb`, {
      params: { exercise_id: exerciseId },
    });
    return getData(res);
  } catch (err) {
    if (err.response?.status === 404) return null;
    throw err;
  }
}

// ── Nutrition ─────────────────────────────────────────────────────────────────

async function logNutrition(fitcoreUserId, data) {
  const res = await client.post(`/users/${fitcoreUserId}/nutrition/entries`, data);
  return getData(res);
}

async function getDailySummary(fitcoreUserId, date) {
  const res = await client.get(`/users/${fitcoreUserId}/nutrition/summary`, {
    params: { date },
  });
  return getData(res);
}

// ── Weight ────────────────────────────────────────────────────────────────────

async function logWeight(fitcoreUserId, data) {
  const res = await client.post(`/users/${fitcoreUserId}/weight`, data);
  return getData(res);
}

async function getWeightHistory(fitcoreUserId, limit = 7) {
  const res = await client.get(`/users/${fitcoreUserId}/weight`, { params: { limit } });
  return getData(res);
}

// ── Goals ─────────────────────────────────────────────────────────────────────

async function getGoals(fitcoreUserId) {
  const res = await client.get(`/users/${fitcoreUserId}/goals`, {
    params: { status: 'active', limit: 25 },
  });
  return getData(res);
}

// ── Summary ───────────────────────────────────────────────────────────────────

async function getTodaySummary(fitcoreUserId, date) {
  const [nutrition, workouts] = await Promise.all([
    getDailySummary(fitcoreUserId, date),
    client.get(`/users/${fitcoreUserId}/workouts`, { params: { date_from: date, date_to: date } })
      .then(r => getData(r))
      .catch(() => []),
  ]);
  return { nutrition, workouts };
}

// ── Exercise Library ──────────────────────────────────────────────────────────

async function searchExercises(query) {
  try {
    const res = await quickClient.get('/exercises', { params: { search: query, limit: 25 } });
    return getData(res);
  } catch {
    return [];
  }
}

async function searchGoals(fitcoreUserId, query) {
  try {
    const res = await quickClient.get(`/users/${fitcoreUserId}/goals`, {
      params: { status: 'active', limit: 25 },
    });
    const goals = getData(res);
    return goals.filter(g => g.title.toLowerCase().includes(query.toLowerCase()));
  } catch {
    return [];
  }
}

// ── Leaderboard ───────────────────────────────────────────────────────────────

async function getLeaderboard(discordUserIds, weekStart, metric) {
  const res = await client.get('/discord/leaderboard', {
    params: {
      discord_user_ids: discordUserIds.join(','),
      week_start: weekStart,
      metric,
    },
  });
  return getData(res);
}

async function getGuildConfig(guildId) {
  const res = await client.get(`/discord/guild-config/${guildId}`);
  return getData(res);
}

async function updateGuildConfig(guildId, leaderboardMetric) {
  const res = await client.put(`/discord/guild-config/${guildId}`, {
    leaderboard_metric: leaderboardMetric,
  });
  return getData(res);
}

module.exports = {
  resolveUser,
  createPendingLink,
  deleteLink,
  createWorkout,
  updateWorkout,
  getPersonalBest,
  logNutrition,
  getDailySummary,
  logWeight,
  getWeightHistory,
  getGoals,
  getTodaySummary,
  searchExercises,
  searchGoals,
  getLeaderboard,
  getGuildConfig,
  updateGuildConfig,
};
