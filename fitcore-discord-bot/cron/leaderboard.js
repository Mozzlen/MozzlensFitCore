const fitcore = require('../api/fitcore');
const { buildLeaderboardEmbed } = require('../utils/embeds');
const { getWeekStart } = require('../utils/formatters');

/**
 * Posts the weekly leaderboard to every configured guild channel.
 * Called by index.js on Sunday at 20:00 local time.
 */
async function postWeeklyLeaderboards(client) {
  for (const [guildId, guild] of client.guilds.cache) {
    try {
      const config = await fitcore.getGuildConfig(guildId).catch(() => null);
      if (!config?.leaderboard_channel_id) continue;

      const channel = guild.channels.cache.get(config.leaderboard_channel_id);
      if (!channel?.isTextBased()) continue;

      const metric = config.leaderboard_metric || 'volume';

      // Fetch all guild member IDs
      await guild.members.fetch();
      const memberIds = [...guild.members.cache.keys()];

      const weekStart = getWeekStart();
      const leaderboard = await fitcore.getLeaderboard(memberIds, weekStart, metric);

      await channel.send({ embeds: [buildLeaderboardEmbed(leaderboard)] });
    } catch (err) {
      console.error(`[leaderboard cron] Failed for guild ${guildId}:`, err.message);
    }
  }
}

module.exports = { postWeeklyLeaderboards };
