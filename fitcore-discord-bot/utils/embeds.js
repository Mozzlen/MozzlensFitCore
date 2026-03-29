const { EmbedBuilder } = require('discord.js');
const { formatVolume, formatWeight, formatTrend, progressBar, medalEmoji, getWeekLabel } = require('./formatters');

const COLORS = {
  success: 0x57F287,
  error: 0xED4245,
  warning: 0xFEE75C,
  info: 0x5865F2,
};

function errorEmbed(title, description) {
  return new EmbedBuilder()
    .setColor(COLORS.error)
    .setTitle(`❌ ${title}`)
    .setDescription(description);
}

function buildWorkoutEmbed(session) {
  const modEmoji = { strength: '🏋️', cardio: '🏃', mobility: '🧘', skill: '🎯', hybrid: '⚡' };
  return new EmbedBuilder()
    .setColor(COLORS.success)
    .setTitle('✅ Workout Logged')
    .setDescription(`**${session.title || 'Untitled Session'}**`)
    .addFields(
      { name: '📅 Date', value: session.date, inline: true },
      { name: `${modEmoji[session.modality] || '💪'} Type`, value: session.modality, inline: true },
      session.duration_minutes
        ? { name: '⏱️ Duration', value: `${session.duration_minutes} min`, inline: true }
        : { name: '\u200b', value: '\u200b', inline: true },
      session.perceived_exertion
        ? { name: '💥 RPE', value: `${session.perceived_exertion}/10`, inline: true }
        : { name: '\u200b', value: '\u200b', inline: true },
    )
    .setFooter({ text: 'Session open — use /log-exercise to add exercises' });
}

function buildExerciseEmbed(exerciseName, sets, sessionTitle) {
  const warmups = sets.filter(s => s.set_type === 'warmup');
  const working = sets.filter(s => s.set_type === 'working');
  const volume = working.reduce((sum, s) => sum + s.weight_kg * (s.reps_actual || 0), 0);

  let lines = [];
  warmups.forEach(s => lines.push(`\`warmup\` ${formatWeight(s.weight_kg)} × ${s.reps_actual}`));
  if (warmups.length && working.length) lines.push('─────────────────────');
  working.forEach(s => lines.push(`\`      \` ${formatWeight(s.weight_kg)} × ${s.reps_actual}`));

  return new EmbedBuilder()
    .setColor(COLORS.success)
    .setTitle(`➕ ${exerciseName}`)
    .setDescription(lines.join('\n'))
    .addFields(
      { name: 'Working Volume', value: formatVolume(volume), inline: true },
      { name: 'Added to', value: sessionTitle || 'Current Session', inline: true },
    );
}

function buildNutritionEmbed(entry, summary) {
  const mealLabel = entry.meal_label ? ` — ${entry.meal_label.replace(/_/g, ' ')}` : '';
  const embed = new EmbedBuilder()
    .setColor(COLORS.success)
    .setTitle(`🍽️ Meal Logged${mealLabel}`)
    .setDescription(`**${entry.food_name}**`)
    .addFields(
      { name: '🔥 Calories', value: `${Math.round(entry.calories_kcal)} kcal`, inline: true },
      { name: '🥩 Protein', value: `${entry.protein_g}g`, inline: true },
      { name: '🍞 Carbs', value: `${entry.carbs_g}g`, inline: true },
      { name: '🫙 Fat', value: `${entry.fat_g}g`, inline: true },
    );

  if (summary) {
    const bar = progressBar(summary.total_calories, summary.targets?.calories_kcal);
    embed.addFields({
      name: 'Today so far',
      value: `${bar}\n🥩 ${summary.total_protein}g protein · 🍞 ${summary.total_carbs}g carbs · 🫙 ${summary.total_fat}g fat`,
    });
  }

  return embed;
}

function buildWeightEmbed(entry, entries) {
  const trend = formatTrend(entries);
  return new EmbedBuilder()
    .setColor(COLORS.success)
    .setTitle('⚖️ Weight Logged')
    .addFields(
      { name: 'Weight', value: `${entry.weight_kg} kg`, inline: true },
      { name: '7-Day Trend', value: trend, inline: true },
      entry.notes ? { name: 'Notes', value: entry.notes, inline: false } : { name: '\u200b', value: '\u200b', inline: false },
    );
}

function buildGoalsEmbed(goals) {
  const groups = { short_term: [], mid_term: [], long_term: [] };
  goals.forEach(g => groups[g.timeframe]?.push(g));

  const embed = new EmbedBuilder().setColor(COLORS.info).setTitle('🎯 Active Goals');

  const labels = { short_term: '⚡ Short Term (≤4 weeks)', mid_term: '📅 Mid Term (4–16 weeks)', long_term: '🏔️ Long Term (16+ weeks)' };
  let hasAny = false;
  for (const [key, label] of Object.entries(labels)) {
    if (groups[key].length) {
      hasAny = true;
      const lines = groups[key].map(g => {
        const date = g.target_date ? ` · 📅 ${g.target_date}` : '';
        const metric = g.metric ? ` · ${g.metric.value}${g.metric.unit}` : '';
        return `**${g.title}**${metric}${date}`;
      });
      embed.addFields({ name: label, value: lines.join('\n') });
    }
  }

  if (!hasAny) embed.setDescription('No active goals. Use the web app to set some!');
  return embed;
}

function buildSummaryEmbed(nutrition, workouts) {
  const embed = new EmbedBuilder().setColor(COLORS.info).setTitle('📊 Today\'s Summary');

  const bar = progressBar(nutrition.total_calories, nutrition.targets?.calories_kcal);
  embed.addFields({
    name: '🍽️ Nutrition',
    value: `${bar}\n🥩 ${nutrition.total_protein}g protein · 🍞 ${nutrition.total_carbs}g carbs · 🫙 ${nutrition.total_fat}g fat`,
  });

  if (workouts && workouts.length > 0) {
    const lines = workouts.map(w =>
      `**${w.title || 'Session'}** · ${w.modality}${w.duration_minutes ? ` · ${w.duration_minutes} min` : ''}`
    );
    embed.addFields({ name: '🏋️ Workouts', value: lines.join('\n') });
  } else {
    embed.addFields({ name: '🏋️ Workouts', value: 'No workout logged today' });
  }

  return embed;
}

function buildPbEmbed(pb) {
  return new EmbedBuilder()
    .setColor(COLORS.info)
    .setTitle(`🏆 Personal Best — ${pb.exercise_name}`)
    .addFields(
      { name: 'Weight', value: formatWeight(pb.weight_kg), inline: true },
      { name: 'Reps', value: `${pb.reps}`, inline: true },
      { name: 'Volume', value: formatVolume(pb.volume), inline: true },
      { name: 'Date', value: pb.date, inline: true },
    );
}

function buildLeaderboardEmbed(leaderboard) {
  const weekLabel = getWeekLabel(leaderboard.week_start);
  const metricLabels = {
    volume: '🏋️ Total Volume',
    sessions: '📅 Sessions Logged',
    protein_consistency: '🥩 Protein Days Hit',
    cardio_kcal: '🏃 Cardio Minutes',
  };
  const metricLabel = metricLabels[leaderboard.metric] || leaderboard.metric;

  const embed = new EmbedBuilder()
    .setColor(COLORS.info)
    .setTitle('🏆 FitCore Weekly Leaderboard')
    .setDescription(`Week of ${weekLabel}\n**Ranked by: ${metricLabel}**`);

  if (!leaderboard.entries.length) {
    embed.addFields({ name: 'No entries', value: 'No one logged a session this week yet!' });
    return embed;
  }

  const lines = leaderboard.entries.map((entry, i) => {
    const medal = medalEmoji(i + 1);
    const value = leaderboard.metric === 'volume'
      ? formatVolume(entry.value)
      : `${Math.round(entry.value)}`;
    return `${medal} **${entry.display_name}** — ${value} · ${entry.sessions} session${entry.sessions !== 1 ? 's' : ''}`;
  });

  embed.addFields({ name: 'Rankings', value: lines.join('\n') });
  return embed;
}

module.exports = {
  errorEmbed,
  buildWorkoutEmbed,
  buildExerciseEmbed,
  buildNutritionEmbed,
  buildWeightEmbed,
  buildGoalsEmbed,
  buildSummaryEmbed,
  buildPbEmbed,
  buildLeaderboardEmbed,
};
