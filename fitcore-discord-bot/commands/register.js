const { SlashCommandBuilder, EmbedBuilder } = require('discord.js');
const fitcore = require('../api/fitcore');
const { errorEmbed } = require('../utils/embeds');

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
    } catch {
      await interaction.editReply({
        embeds: [errorEmbed('Error', 'Could not generate a registration link. Try again in a moment.')],
      });
    }
  },
};
