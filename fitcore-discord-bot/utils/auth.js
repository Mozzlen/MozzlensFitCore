const fitcore = require('../api/fitcore');
const { errorEmbed } = require('./embeds');

/**
 * Resolves the Discord user to a FitCore user ID.
 * If not linked, replies ephemerally and returns null.
 * Commands should early-return if this returns null.
 */
async function requireRegistered(interaction) {
  try {
    const fitcoreUserId = await fitcore.resolveUser(interaction.user.id);
    if (!fitcoreUserId) {
      await interaction.reply({
        embeds: [errorEmbed(
          'FitCore account required',
          'You need a FitCore account linked to use this bot.\n' +
          'Run `/register` to link your account.'
        )],
        ephemeral: true,
      });
      return null;
    }
    return fitcoreUserId;
  } catch {
    await interaction.reply({
      embeds: [errorEmbed('Connection error', 'Could not connect to FitCore. Try again in a moment.')],
      ephemeral: true,
    });
    return null;
  }
}

/**
 * Guards community-only commands against DM use.
 * Returns false and replies if used in a DM.
 */
async function requireGuild(interaction) {
  if (!interaction.inGuild()) {
    await interaction.reply({
      embeds: [errorEmbed(
        'Server only',
        'This command only works in a server. Join a FitCore server to use community features.'
      )],
      ephemeral: true,
    });
    return false;
  }
  return true;
}

module.exports = { requireRegistered, requireGuild };
