const { SlashCommandBuilder } = require('discord.js');
const fitcore = require('../api/fitcore');
const { requireRegistered } = require('../utils/auth');
const { buildSummaryEmbed, errorEmbed } = require('../utils/embeds');
const { todayIso } = require('../utils/formatters');

module.exports = {
  data: new SlashCommandBuilder()
    .setName('summary')
    .setDescription("View today's nutrition and workout summary"),

  async execute(interaction) {
    const fitcoreUserId = await requireRegistered(interaction);
    if (!fitcoreUserId) return;

    await interaction.deferReply({ ephemeral: true });

    try {
      const { nutrition, workouts } = await fitcore.getTodaySummary(fitcoreUserId, todayIso());
      await interaction.editReply({ embeds: [buildSummaryEmbed(nutrition, workouts)] });
    } catch {
      await interaction.editReply({
        embeds: [errorEmbed('Error', 'Could not fetch summary. Try again in a moment.')],
      });
    }
  },
};
