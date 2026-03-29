const { SlashCommandBuilder, ModalBuilder, TextInputBuilder, TextInputStyle, ActionRowBuilder } = require('discord.js');
const fitcore = require('../api/fitcore');
const { requireRegistered } = require('../utils/auth');
const { errorEmbed } = require('../utils/embeds');

module.exports = {
  data: new SlashCommandBuilder()
    .setName('log-exercise')
    .setDescription('Add an exercise to your open workout session')
    .addStringOption(opt =>
      opt.setName('exercise').setDescription('Exercise name').setRequired(true).setAutocomplete(true))
    .addNumberOption(opt => opt.setName('rpe').setDescription('Exercise RPE (1–10)').setRequired(false).setMinValue(1).setMaxValue(10))
    .addIntegerOption(opt => opt.setName('duration_seconds').setDescription('Duration in seconds (cardio/timed)').setRequired(false))
    .addNumberOption(opt => opt.setName('distance_km').setDescription('Distance in km (cardio)').setRequired(false))
    .addStringOption(opt => opt.setName('notes').setDescription('Notes for this exercise').setRequired(false)),

  async autocomplete(interaction) {
    const focused = interaction.options.getFocused();
    const exercises = await fitcore.searchExercises(focused);
    await interaction.respond(
      exercises.slice(0, 25).map(e => ({ name: e.name, value: `${e.id}|${e.name}` }))
    );
  },

  async execute(interaction) {
    const fitcoreUserId = await requireRegistered(interaction);
    if (!fitcoreUserId) return;

    // Check for open session
    const openSession = interaction.client.openSessions.get(interaction.user.id);
    if (!openSession || Date.now() > openSession.expires_at) {
      interaction.client.openSessions.delete(interaction.user.id);
      return interaction.reply({
        embeds: [errorEmbed('No open session', 'No open workout session. Run `/log-workout` to start one first.')],
        ephemeral: true,
      });
    }

    const exerciseRaw = interaction.options.getString('exercise');
    // exerciseRaw is "id|name" from autocomplete, or just a name if typed manually
    const parts = exerciseRaw.split('|');
    const exerciseId = parts.length === 2 ? parts[0] : null;
    const exerciseName = parts.length === 2 ? parts[1] : exerciseRaw;

    // Encode context in modal customId (truncate name to keep under 100 chars)
    const nameTrunc = exerciseName.slice(0, 15);
    const customId = `log-exercise|${exerciseId || 'none'}|${nameTrunc}|${openSession.session_id}`;

    const modal = new ModalBuilder()
      .setCustomId(customId)
      .setTitle(`Log Sets — ${exerciseName.slice(0, 40)}`);

    const setsInput = new TextInputBuilder()
      .setCustomId('sets')
      .setLabel('Enter one set per line: weight × reps')
      .setStyle(TextInputStyle.Paragraph)
      .setPlaceholder('100x5\n110x5\n120x3\n60x5w  (add w for warmup)')
      .setRequired(true)
      .setMaxLength(500);

    modal.addComponents(new ActionRowBuilder().addComponents(setsInput));
    await interaction.showModal(modal);
  },
};
