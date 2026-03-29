require('dotenv').config();
const fs = require('fs');
const path = require('path');
const { Client, GatewayIntentBits, Partials, Collection } = require('discord.js');
const fitcore = require('./api/fitcore');
const { errorEmbed, buildExerciseEmbed } = require('./utils/embeds');
const { parseSetLines } = require('./utils/formatters');
const { postWeeklyLeaderboards } = require('./cron/leaderboard');

// ── Client ────────────────────────────────────────────────────────────────────

const client = new Client({
  intents: [GatewayIntentBits.Guilds, GatewayIntentBits.GuildMembers],
  partials: [Partials.Channel], // required for DM support
});

// In-memory open session store: discordUserId → { session_id, fitcore_user_id, session_title, expires_at }
client.openSessions = new Collection();

// ── Load Commands ─────────────────────────────────────────────────────────────

client.commands = new Collection();
const commandsPath = path.join(__dirname, 'commands');
for (const file of fs.readdirSync(commandsPath).filter(f => f.endsWith('.js'))) {
  const command = require(path.join(commandsPath, file));
  if (command.data && command.execute) {
    client.commands.set(command.data.name, command);
  }
}

// ── Event: Ready ──────────────────────────────────────────────────────────────

client.once('ready', () => {
  console.log(`[FitCore] Logged in as ${client.user.tag}`);
  scheduleCronJobs();
});

// ── Event: Interaction ────────────────────────────────────────────────────────

client.on('interactionCreate', async interaction => {
  if (interaction.isAutocomplete()) {
    const command = client.commands.get(interaction.commandName);
    if (command?.autocomplete) {
      try {
        await command.autocomplete(interaction);
      } catch (err) {
        console.error(`[autocomplete] ${interaction.commandName}:`, err.message);
      }
    }
    return;
  }

  if (interaction.isModalSubmit()) {
    await handleModalSubmit(interaction);
    return;
  }

  if (!interaction.isChatInputCommand()) return;

  const command = client.commands.get(interaction.commandName);
  if (!command) return;

  try {
    await command.execute(interaction);
  } catch (err) {
    console.error(`[command] ${interaction.commandName}:`, err);
    const reply = { embeds: [errorEmbed('Unexpected error', 'Something went wrong. Please try again.')], ephemeral: true };
    if (interaction.deferred || interaction.replied) {
      await interaction.editReply(reply).catch(() => {});
    } else {
      await interaction.reply(reply).catch(() => {});
    }
  }
});

// ── Modal Handler ─────────────────────────────────────────────────────────────

async function handleModalSubmit(interaction) {
  const [prefix, exerciseId, nameTrunc, sessionId] = interaction.customId.split('|');

  if (prefix !== 'log-exercise') return;

  await interaction.deferReply({ ephemeral: true });

  try {
    const rawText = interaction.fields.getTextInputValue('sets');
    let sets;
    try {
      sets = parseSetLines(rawText);
    } catch (err) {
      return interaction.editReply({
        embeds: [errorEmbed('Invalid sets', err.message)],
      });
    }

    // Re-validate open session
    const openSession = client.openSessions.get(interaction.user.id);
    if (!openSession || openSession.session_id !== sessionId || Date.now() > openSession.expires_at) {
      client.openSessions.delete(interaction.user.id);
      return interaction.editReply({
        embeds: [errorEmbed('Session expired', 'Your workout session has expired. Run `/log-workout` to start a new one.')],
      });
    }

    const resolvedExerciseId = exerciseId === 'none' ? null : exerciseId;

    const payload = {
      exercises: [
        {
          exercise_id: resolvedExerciseId,
          exercise_name: nameTrunc,
          sets,
        },
      ],
    };

    const updated = await fitcore.updateWorkout(
      openSession.fitcore_user_id,
      openSession.session_id,
      payload
    );

    // Find the exercise we just added (last one matching name)
    const addedExercise = [...(updated.exercises || [])].reverse()
      .find(e => resolvedExerciseId ? e.exercise_id === resolvedExerciseId : e.exercise_name === nameTrunc);

    const addedSets = addedExercise?.sets || sets;

    await interaction.editReply({
      embeds: [buildExerciseEmbed(nameTrunc, addedSets, openSession.session_title)],
    });
  } catch (err) {
    console.error('[modal] log-exercise:', err);
    await interaction.editReply({
      embeds: [errorEmbed('Error', 'Could not save exercise. Try again in a moment.')],
    });
  }
}

// ── Cron Jobs ─────────────────────────────────────────────────────────────────

function scheduleCronJobs() {
  // Check every minute if it's Sunday at 20:00
  setInterval(() => {
    const now = new Date();
    if (now.getDay() === 0 && now.getHours() === 20 && now.getMinutes() === 0) {
      console.log('[cron] Posting weekly leaderboards');
      postWeeklyLeaderboards(client).catch(err =>
        console.error('[cron] leaderboard error:', err.message)
      );
    }
  }, 60 * 1000);
}

// ── Start ─────────────────────────────────────────────────────────────────────

client.login(process.env.DISCORD_TOKEN);
