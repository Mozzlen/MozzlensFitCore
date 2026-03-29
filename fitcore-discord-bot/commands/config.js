const { SlashCommandBuilder, PermissionFlagsBits } = require('discord.js');
const fitcore = require('../api/fitcore');
const { requireGuild } = require('../utils/auth');
const { errorEmbed } = require('../utils/embeds');
const { EmbedBuilder } = require('discord.js');

const METRIC_LABELS = {
  volume: 'Total Volume (kg)',
  sessions: 'Sessions Logged',
  protein_consistency: 'Protein Days Hit',
  cardio_kcal: 'Cardio Minutes',
};

module.exports = {
  data: new SlashCommandBuilder()
    .setName('config')
    .setDescription('Configure FitCore settings for this server')
    .setDefaultMemberPermissions(PermissionFlagsBits.ManageGuild)
    .addSubcommand(sub =>
      sub.setName('leaderboard-metric')
        .setDescription('Set the metric used for the weekly leaderboard')
        .addStringOption(opt =>
          opt.setName('metric').setDescription('Metric to rank by').setRequired(true)
            .addChoices(
              { name: 'Total Volume', value: 'volume' },
              { name: 'Sessions Logged', value: 'sessions' },
              { name: 'Protein Days Hit', value: 'protein_consistency' },
              { name: 'Cardio Minutes', value: 'cardio_kcal' },
            )))
    .addSubcommand(sub =>
      sub.setName('view')
        .setDescription('View current server configuration')),

  async execute(interaction) {
    if (!requireGuild(interaction)) return;

    await interaction.deferReply({ ephemeral: true });

    const sub = interaction.options.getSubcommand();

    try {
      if (sub === 'leaderboard-metric') {
        const metric = interaction.options.getString('metric');
        await fitcore.updateGuildConfig(interaction.guildId, metric);

        const embed = new EmbedBuilder()
          .setColor(0x57F287)
          .setTitle('✅ Config Updated')
          .setDescription(`Leaderboard metric set to **${METRIC_LABELS[metric]}**`);

        await interaction.editReply({ embeds: [embed] });
      } else {
        const config = await fitcore.getGuildConfig(interaction.guildId).catch(() => null);
        const metric = config?.leaderboard_metric || 'volume';

        const embed = new EmbedBuilder()
          .setColor(0x5865F2)
          .setTitle('⚙️ Server Configuration')
          .addFields({ name: 'Leaderboard Metric', value: METRIC_LABELS[metric] || metric });

        await interaction.editReply({ embeds: [embed] });
      }
    } catch {
      await interaction.editReply({
        embeds: [errorEmbed('Error', 'Could not update config. Try again in a moment.')],
      });
    }
  },
};
