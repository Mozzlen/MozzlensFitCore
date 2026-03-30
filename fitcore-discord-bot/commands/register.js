const { SlashCommandBuilder, EmbedBuilder } = require('discord.js');
const fitcore = require('../api/fitcore');
const { errorEmbed } = require('../utils/embeds');

const POLL_INTERVAL_MS = 10_000;  // check every 10 seconds
const POLL_TIMEOUT_MS  = 10 * 60 * 1000; // stop after 10 minutes

module.exports = {
  data: new SlashCommandBuilder()
    .setName('register')
    .setDescription('Link your Discord account to your FitCore account'),

  async execute(interaction) {
    await interaction.deferReply({ ephemeral: true });

    try {
      const result = await fitcore.createPendingLink(interaction.user.id);

      const embed = new EmbedBuilder()
        .setColor(0x5865F2)
        .setTitle('🔗 Link Your FitCore Account')
        .setDescription(
          `Click the link below to connect your FitCore account.\n\n` +
          `👉 **[Connect FitCore Account](${result.link_url})**\n\n` +
          `⏱️ This link expires in 10 minutes.\n\n` +
          `Don't have an account? Sign up at your FitCore instance first.`
        );

      await interaction.editReply({ embeds: [embed] });

      // Poll for successful link and post public confirmation when detected
      _pollForLink(interaction);
    } catch {
      await interaction.editReply({
        embeds: [errorEmbed('Error', 'Could not generate a registration link. Try again in a moment.')],
      });
    }
  },
};

function _pollForLink(interaction) {
  const start = Date.now();

  const interval = setInterval(async () => {
    try {
      if (Date.now() - start > POLL_TIMEOUT_MS) {
        clearInterval(interval);
        return;
      }

      const fitcoreUserId = await fitcore.resolveUser(interaction.user.id);
      if (!fitcoreUserId) return; // not linked yet, keep polling

      clearInterval(interval);

      // Post a public welcome message in the channel
      const welcomeEmbed = new EmbedBuilder()
        .setColor(0x57F287)
        .setTitle('🎉 New Member Joined FitCore!')
        .setDescription(
          `Welcome <@${interaction.user.id}>! Your Discord account is now linked to FitCore.\n\n` +
          `Use \`/help\` to see all available commands and start tracking your fitness journey! 💪`
        );

      if (interaction.channel) {
        await interaction.channel.send({ embeds: [welcomeEmbed] });
      }

      // Update the ephemeral reply too
      await interaction.editReply({
        embeds: [
          new EmbedBuilder()
            .setColor(0x57F287)
            .setTitle('✅ Account Linked!')
            .setDescription('Your FitCore account is now connected. Use `/help` to get started.'),
        ],
      }).catch(() => {}); // ignore if interaction expired
    } catch {
      // silently ignore poll errors
    }
  }, POLL_INTERVAL_MS);
}
