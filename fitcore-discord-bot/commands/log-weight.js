const { SlashCommandBuilder } = require('discord.js');
const fitcore = require('../api/fitcore');
const { requireRegistered } = require('../utils/auth');
const { buildWeightEmbed, errorEmbed } = require('../utils/embeds');
const { todayIso } = require('../utils/formatters');

module.exports = {
  data: new SlashCommandBuilder()
    .setName('log-weight')
    .setDescription('Log your bodyweight')
    .addNumberOption(opt => opt.setName('weight_kg').setDescription('Weight in kg').setRequired(true).setMinValue(20).setMaxValue(400))
    .addStringOption(opt => opt.setName('notes').setDescription('e.g. "morning, fasted"').setRequired(false)),

  async execute(interaction) {
    const fitcoreUserId = await requireRegistered(interaction);
    if (!fitcoreUserId) return;

    await interaction.deferReply({ ephemeral: true });

    try {
      const payload = {
        date: todayIso(),
        weight_kg: interaction.options.getNumber('weight_kg'),
        notes: interaction.options.getString('notes') || null,
      };

      const [entry, history] = await Promise.all([
        fitcore.logWeight(fitcoreUserId, payload),
        fitcore.getWeightHistory(fitcoreUserId, 7).catch(() => []),
      ]);

      await interaction.editReply({ embeds: [buildWeightEmbed(entry, history)] });
    } catch {
      await interaction.editReply({
        embeds: [errorEmbed('Error', 'Could not log weight. Try again in a moment.')],
      });
    }
  },
};
