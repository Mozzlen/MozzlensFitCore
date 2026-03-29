const { SlashCommandBuilder } = require('discord.js');
const fitcore = require('../api/fitcore');
const { requireRegistered } = require('../utils/auth');
const { buildPbEmbed, errorEmbed } = require('../utils/embeds');

module.exports = {
  data: new SlashCommandBuilder()
    .setName('pb')
    .setDescription('Look up your personal best for an exercise')
    .addStringOption(opt =>
      opt.setName('exercise').setDescription('Exercise name').setRequired(true).setAutocomplete(true)),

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

    await interaction.deferReply({ ephemeral: true });

    try {
      const exerciseRaw = interaction.options.getString('exercise');
      const parts = exerciseRaw.split('|');
      const exerciseId = parts.length === 2 ? parts[0] : null;
      const exerciseName = parts.length === 2 ? parts[1] : exerciseRaw;

      if (!exerciseId) {
        return interaction.editReply({
          embeds: [errorEmbed('Not found', 'Please select an exercise from the autocomplete list.')],
        });
      }

      const pb = await fitcore.getPersonalBest(fitcoreUserId, exerciseId);

      if (!pb) {
        return interaction.editReply({
          embeds: [errorEmbed('No data', `No sets logged for **${exerciseName}** yet.`)],
        });
      }

      await interaction.editReply({ embeds: [buildPbEmbed({ ...pb, exercise_name: exerciseName })] });
    } catch {
      await interaction.editReply({
        embeds: [errorEmbed('Error', 'Could not fetch personal best. Try again in a moment.')],
      });
    }
  },
};
