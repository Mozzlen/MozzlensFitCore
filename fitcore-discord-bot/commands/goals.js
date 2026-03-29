const { SlashCommandBuilder } = require('discord.js');
const fitcore = require('../api/fitcore');
const { requireRegistered } = require('../utils/auth');
const { buildGoalsEmbed, errorEmbed } = require('../utils/embeds');

module.exports = {
  data: new SlashCommandBuilder()
    .setName('goals')
    .setDescription('View your active goals'),

  async execute(interaction) {
    const fitcoreUserId = await requireRegistered(interaction);
    if (!fitcoreUserId) return;

    await interaction.deferReply({ ephemeral: true });

    try {
      const goals = await fitcore.getGoals(fitcoreUserId);
      await interaction.editReply({ embeds: [buildGoalsEmbed(goals)] });
    } catch {
      await interaction.editReply({
        embeds: [errorEmbed('Error', 'Could not fetch goals. Try again in a moment.')],
      });
    }
  },
};
