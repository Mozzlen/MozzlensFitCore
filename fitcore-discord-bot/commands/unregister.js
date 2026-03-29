const { SlashCommandBuilder, EmbedBuilder } = require('discord.js');
const fitcore = require('../api/fitcore');
const { errorEmbed } = require('../utils/embeds');

module.exports = {
  data: new SlashCommandBuilder()
    .setName('unregister')
    .setDescription('Unlink your Discord account from FitCore'),

  async execute(interaction) {
    await interaction.deferReply({ ephemeral: true });

    try {
      await fitcore.deleteLink(interaction.user.id);

      const embed = new EmbedBuilder()
        .setColor(0xFEE75C)
        .setTitle('🔓 Account Unlinked')
        .setDescription('Your Discord account has been unlinked from FitCore.\nYour FitCore data has not been deleted.');

      await interaction.editReply({ embeds: [embed] });
    } catch {
      await interaction.editReply({
        embeds: [errorEmbed('Error', 'Something went wrong. Try again in a moment.')],
      });
    }
  },
};
