const { SlashCommandBuilder } = require('discord.js');
const fitcore = require('../api/fitcore');
const { requireRegistered } = require('../utils/auth');
const { buildWorkoutEmbed, errorEmbed } = require('../utils/embeds');
const { todayIso } = require('../utils/formatters');

module.exports = {
  data: new SlashCommandBuilder()
    .setName('log-workout')
    .setDescription('Log a workout session')
    .addStringOption(opt =>
      opt.setName('modality').setDescription('Type of workout').setRequired(true)
        .addChoices(
          { name: 'Strength', value: 'strength' },
          { name: 'Cardio', value: 'cardio' },
          { name: 'Mobility', value: 'mobility' },
          { name: 'Skill / Sport', value: 'skill' },
          { name: 'Hybrid', value: 'hybrid' },
        ))
    .addStringOption(opt => opt.setName('title').setDescription('Session title').setRequired(false))
    .addIntegerOption(opt => opt.setName('duration_minutes').setDescription('Duration in minutes').setRequired(false).setMinValue(1).setMaxValue(480))
    .addIntegerOption(opt => opt.setName('rpe').setDescription('Overall session RPE (1–10)').setRequired(false).setMinValue(1).setMaxValue(10))
    .addStringOption(opt => opt.setName('notes').setDescription('Session notes').setRequired(false))
    .addStringOption(opt =>
      opt.setName('goal').setDescription('Link to a goal').setRequired(false).setAutocomplete(true)),

  async autocomplete(interaction) {
    const fitcoreUserId = await fitcore.resolveUser(interaction.user.id);
    if (!fitcoreUserId) return interaction.respond([]);
    const focused = interaction.options.getFocused();
    const goals = await fitcore.searchGoals(fitcoreUserId, focused);
    await interaction.respond(
      goals.slice(0, 25).map(g => ({ name: g.title, value: g.id }))
    );
  },

  async execute(interaction) {
    const fitcoreUserId = await requireRegistered(interaction);
    if (!fitcoreUserId) return;

    await interaction.deferReply({ ephemeral: true });

    try {
      const modality = interaction.options.getString('modality');
      const title = interaction.options.getString('title');
      const durationMinutes = interaction.options.getInteger('duration_minutes');
      const rpe = interaction.options.getInteger('rpe');
      const notes = interaction.options.getString('notes');
      const goalId = interaction.options.getString('goal');

      const payload = {
        date: todayIso(),
        modality,
        title: title || null,
        duration_minutes: durationMinutes || null,
        perceived_exertion: rpe || null,
        notes: notes || null,
        linked_goal_ids: goalId ? [goalId] : null,
        exercises: [],
      };

      const session = await fitcore.createWorkout(fitcoreUserId, payload);

      // Store open session for /log-exercise (2 hour window)
      interaction.client.openSessions.set(interaction.user.id, {
        session_id: session.id,
        fitcore_user_id: fitcoreUserId,
        session_title: session.title || 'Session',
        expires_at: Date.now() + 2 * 60 * 60 * 1000,
      });

      await interaction.editReply({ embeds: [buildWorkoutEmbed(session)] });
    } catch {
      await interaction.editReply({
        embeds: [errorEmbed('Error', 'Could not log workout. Try again in a moment.')],
      });
    }
  },
};
