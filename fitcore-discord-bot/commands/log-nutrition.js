const { SlashCommandBuilder } = require('discord.js');
const fitcore = require('../api/fitcore');
const { requireRegistered } = require('../utils/auth');
const { buildNutritionEmbed, errorEmbed } = require('../utils/embeds');
const { todayIso } = require('../utils/formatters');

module.exports = {
  data: new SlashCommandBuilder()
    .setName('log-nutrition')
    .setDescription('Log a meal or food entry')
    .addStringOption(opt => opt.setName('food').setDescription('Food name').setRequired(true))
    .addIntegerOption(opt => opt.setName('calories').setDescription('Calories (kcal)').setRequired(true).setMinValue(0))
    .addNumberOption(opt => opt.setName('protein').setDescription('Protein (g)').setRequired(true).setMinValue(0))
    .addNumberOption(opt => opt.setName('carbs').setDescription('Carbs (g)').setRequired(true).setMinValue(0))
    .addNumberOption(opt => opt.setName('fat').setDescription('Fat (g)').setRequired(true).setMinValue(0))
    .addStringOption(opt =>
      opt.setName('meal').setDescription('Meal type').setRequired(false)
        .addChoices(
          { name: 'Breakfast', value: 'breakfast' },
          { name: 'Lunch', value: 'lunch' },
          { name: 'Dinner', value: 'dinner' },
          { name: 'Snack', value: 'snack' },
          { name: 'Pre Workout', value: 'pre_workout' },
          { name: 'Post Workout', value: 'post_workout' },
        )),

  async execute(interaction) {
    const fitcoreUserId = await requireRegistered(interaction);
    if (!fitcoreUserId) return;

    await interaction.deferReply({ ephemeral: true });

    try {
      const payload = {
        date: todayIso(),
        food_name: interaction.options.getString('food'),
        calories_kcal: interaction.options.getInteger('calories'),
        protein_g: interaction.options.getNumber('protein'),
        carbs_g: interaction.options.getNumber('carbs'),
        fat_g: interaction.options.getNumber('fat'),
        meal_label: interaction.options.getString('meal') || null,
      };

      const [entry, summary] = await Promise.all([
        fitcore.logNutrition(fitcoreUserId, payload),
        fitcore.getDailySummary(fitcoreUserId, todayIso()).catch(() => null),
      ]);

      await interaction.editReply({ embeds: [buildNutritionEmbed(entry, summary)] });
    } catch {
      await interaction.editReply({
        embeds: [errorEmbed('Error', 'Could not log nutrition entry. Try again in a moment.')],
      });
    }
  },
};
