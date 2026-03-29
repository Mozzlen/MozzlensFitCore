const { SlashCommandBuilder } = require('discord.js');
const fitcore = require('../api/fitcore');
const { requireGuild } = require('../utils/auth');
const { buildLeaderboardEmbed, errorEmbed } = require('../utils/embeds');
const { getWeekStart } = require('../utils/formatters');

module.exports = {
  data: new SlashCommandBuilder()
    .setName('leaderboard')
    .setDescription('Show the weekly server leaderboard'),

  async execute(interaction) {
    if (!requireGuild(interaction)) return;

    await interaction.deferReply();

    try {
      const config = await fitcore.getGuildConfig(interaction.guildId).catch(() => null);
      const metric = config?.leaderboard_metric || 'volume';

      // Fetch all guild members and filter to those registered with FitCore
      await interaction.guild.members.fetch();
      const memberIds = [...interaction.guild.members.cache.keys()];

      const weekStart = getWeekStart();
      const leaderboard = await fitcore.getLeaderboard(memberIds, weekStart, metric);

      await interaction.editReply({ embeds: [buildLeaderboardEmbed(leaderboard)] });
    } catch {
      await interaction.editReply({
        embeds: [errorEmbed('Error', 'Could not fetch leaderboard. Try again in a moment.')],
      });
    }
  },
};
