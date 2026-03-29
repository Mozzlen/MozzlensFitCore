const { SlashCommandBuilder, EmbedBuilder } = require('discord.js');

module.exports = {
  data: new SlashCommandBuilder()
    .setName('help')
    .setDescription('Show all available FitCore commands'),

  async execute(interaction) {
    const embed = new EmbedBuilder()
      .setColor(0x5865F2)
      .setTitle('💪 FitCore Bot — Commands')
      .addFields(
        {
          name: '🔗 Account',
          value: [
            '`/register` — Link your Discord account to FitCore',
            '`/unregister` — Unlink your account',
          ].join('\n'),
        },
        {
          name: '🏋️ Workouts',
          value: [
            '`/log-workout` — Start a workout session',
            '`/log-exercise` — Add an exercise to your open session',
            '`/pb` — Look up your personal best for an exercise',
          ].join('\n'),
        },
        {
          name: '🍽️ Nutrition',
          value: [
            '`/log-nutrition` — Log a meal or food entry',
            '`/summary` — View today\'s nutrition and workout summary',
          ].join('\n'),
        },
        {
          name: '⚖️ Body',
          value: [
            '`/log-weight` — Log your bodyweight',
            '`/goals` — View your active goals',
          ].join('\n'),
        },
        {
          name: '🏆 Community',
          value: [
            '`/leaderboard` — Show the weekly server leaderboard',
            '`/config` — Configure server settings (admins only)',
          ].join('\n'),
        },
        {
          name: '💡 Tips',
          value: [
            '• All logging commands are private (only you see the reply)',
            '• After `/log-workout`, use `/log-exercise` within 2 hours to add sets',
            '• Use the web app to manage goals and detailed settings',
          ].join('\n'),
        },
      )
      .setFooter({ text: 'FitCore — Track smarter, train harder' });

    await interaction.reply({ embeds: [embed], ephemeral: true });
  },
};
