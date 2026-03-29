# FitCore Discord Bot — Setup Guide & PRD

**Version**: 1.1  
**Status**: Draft  
**Last Updated**: 2026-03-29  
**Author**: Christian

---

## Part 1: Discord Setup Guide (Do This First)

This section walks through everything you need to do in the Discord Developer Portal and Discord app before writing a single line of code.

---

### Step 1 — Create a Discord Account (if needed)

If you don't already have a Discord account, go to https://discord.com and sign up. Discord is free.

---

### Step 2 — Create Your Discord Server

This will be your private server (or community server later) where the bot lives.

1. Open Discord (browser or desktop app)
2. Click the **+** icon in the left sidebar (below your server list)
3. Select **"Create My Own"**
4. Choose **"For me and my friends"** (you can change this later for community use)
5. Give it a name — e.g. `FitCore` or `FitCore Training`
6. Click **Create**

You now have a server. By default it comes with a `#general` channel. You'll add more channels later.

**Recommended channel structure to create now:**

Go to your server, click the **+** next to "Text Channels", and create:

| Channel Name    | Purpose                             |
| --------------- | ----------------------------------- |
| `#workouts`     | Logging workout sessions            |
| `#nutrition`    | Logging meals and macros            |
| `#goals`        | Goal updates and check-ins          |
| `#leaderboard`  | Bot posts weekly summaries here     |
| `#bot-commands` | General bot interaction and testing |

---

### Step 3 — Create a Discord Application

1. Go to https://discord.com/developers/applications
2. Click **"New Application"** (top right)
3. Give it a name — e.g. `FitCore Bot`
4. Agree to the Terms of Service
5. Click **Create**

You are now in the application dashboard. This is where all your bot configuration lives.

---

### Step 4 — Create the Bot User

1. In the left sidebar of the application dashboard, click **"Bot"**
2. Click **"Add Bot"** → confirm with **"Yes, do it!"**
3. Under the bot's username, you can set a custom name and avatar if you want
4. Scroll down to **"Privileged Gateway Intents"** and enable:
   - ✅ **Server Members Intent** — needed to identify users
   - ✅ **Message Content Intent** — needed if you want free-text command support
5. Click **"Save Changes"**

---

### Step 5 — Get Your Bot Token

> ⚠️ **Your bot token is a secret. Never commit it to GitHub or share it publicly. Treat it like a password.**

1. On the **Bot** page, under the bot username, click **"Reset Token"**
2. Confirm the reset
3. Copy the token and save it somewhere safe (a `.env` file in your project)

You will use this token in your bot code as `DISCORD_BOT_TOKEN`.

---

### Step 6 — Configure OAuth2 Permissions

This generates the URL you'll use to invite the bot to your server.

1. In the left sidebar, click **"OAuth2"** → **"URL Generator"**
2. Under **Scopes**, check:
   - ✅ `bot`
   - ✅ `applications.commands` (required for slash commands)
3. Under **Bot Permissions**, check:
   - ✅ Send Messages
   - ✅ Use Slash Commands
   - ✅ Embed Links (for rich response cards)
   - ✅ Read Message History
   - ✅ Add Reactions (optional, for quick confirmations)
4. Copy the generated URL at the bottom of the page

---

### Step 7 — Invite the Bot to Your Server

1. Paste the URL from Step 6 into your browser
2. Select your FitCore server from the dropdown
3. Click **"Authorise"**
4. Complete the CAPTCHA if prompted

Your bot will now appear in your server's member list (shown as offline until you run the bot code).

---

### Step 8 — Get Your Server and Channel IDs

You'll need these for the bot to post proactive messages (e.g. leaderboards) to specific channels.

1. In Discord, go to **User Settings** → **Advanced** → enable **Developer Mode**
2. Right-click your server name → **"Copy Server ID"** — save this as `DISCORD_GUILD_ID`
3. Right-click the `#leaderboard` channel → **"Copy Channel ID"** — save this as `DISCORD_LEADERBOARD_CHANNEL_ID`
4. Repeat for any other channels you want the bot to post to

---

### Step 9 — Environment Variables Summary

By the end of setup you should have these values ready for your `.env` file:

```env
# Discord
DISCORD_BOT_TOKEN=your_bot_token_here
DISCORD_GUILD_ID=your_server_id_here
DISCORD_LEADERBOARD_CHANNEL_ID=your_leaderboard_channel_id_here
DISCORD_WORKOUTS_CHANNEL_ID=your_workouts_channel_id_here
DISCORD_NUTRITION_CHANNEL_ID=your_nutrition_channel_id_here

# FitCore API
FITCORE_API_BASE_URL=https://your-api-url.com/api/v1
FITCORE_API_INTERNAL_SECRET=your_internal_secret_for_bot_to_api_calls
```

---

### Step 10 — Recommended Tech Stack for the Bot

| Layer           | Recommendation             | Notes                             |
| --------------- | -------------------------- | --------------------------------- |
| Runtime         | Node.js 20+                | LTS, widely supported             |
| Discord library | `discord.js` v14           | Most mature JS Discord library    |
| HTTP client     | `axios` or native `fetch`  | For calling your FitCore API      |
| Scheduler       | `node-cron`                | For weekly leaderboard posts      |
| Environment     | `dotenv`                   | For loading `.env` variables      |
| Hosting         | Railway, Render, or Fly.io | Same platform as your API ideally |

**Install command to get started:**

```bash
npm init -y
npm install discord.js axios dotenv node-cron
```

---

## Part 2: Product Requirements Document

---

## 1. Overview

The FitCore Discord Bot is a conversational logging interface for the FitCore API, designed for fast, low-friction workout, nutrition, and goal logging from within a Discord server. It is optimised for mobile Discord use — at the gym, immediately after eating, or on the move.

The bot serves two purposes:

1. **Personal logging surface** — fast slash command input that writes directly to the FitCore API
2. **Community layer** — proactive posts to shared channels (leaderboards, PRs, milestones) that create accountability and engagement within a friend group

The bot is not a replacement for the FitCore web app. It handles fast input and lightweight output. Detailed planning, programme creation, and analytics remain in the web UI.

---

## 2. Users

**Primary user**: Christian (solo use initially) — needs the fastest possible path from gym floor to logged workout.

**Secondary users**: Friends invited to the community server — need to register their FitCore accounts and log their own data independently, while sharing a leaderboard.

---

## 3. Core Design Principles

**Speed above all for logging** — every logging command should complete in 2 interactions maximum: one command, one confirmation. No multi-step wizards for basic logging.

**Structured input via slash commands** — use Discord's native slash command UI to handle input validation and field hints rather than building a free-text parser.

**Rich but scannable output** — use Discord embeds for responses. Every confirmation card should be readable in under 5 seconds.

**API-first, bot-thin** — the bot contains no business logic. It translates Discord interactions into FitCore API calls and formats the responses. All data lives in the API.

**DM logging supported** — all logging commands (`/log-workout`, `/log-exercise`, `/log-nutrition`, `/log-weight`) work identically whether used in a server channel or in a direct message with the bot. Community commands (`/leaderboard`, `/config`) are server-only and will not respond in DMs.

**Account required, no exceptions** — every user must have a FitCore account linked before the bot responds to any command. This is the foundation for a future paid subscription tier.

**Per-user isolation** — all data is scoped to the authenticated FitCore user. The bot never mixes data between users.

---

## 4. Identity & Registration

### 4.1 Registration Flow

Before a user can log anything, they must link their Discord account to their FitCore account. A FitCore account is required — unregistered users cannot use the bot in any capacity. This is a one-time flow.

**Trigger**: User runs `/register` for the first time, or runs any logging command before registering.

**Flow**:

```
User: /register
Bot (ephemeral reply):
  "To link your FitCore account, click the link below.
   It expires in 10 minutes.
   👉 https://fitcore.app/connect?token=abc123xyz

   Don't have an account? Sign up at https://fitcore.app/signup"

User clicks link → logs into FitCore web → accounts linked

Bot DMs user: "✅ You're all set! Your Discord account is now linked to your FitCore account.
Try /log-workout to get started."
```

**Unregistered user attempting any command**:

```
❌ FitCore account required
─────────────────────────────────────
You need a FitCore account to use this bot.
👉 Sign up at https://fitcore.app/signup
Once you have an account, run /register to link it.
```

**Notes**:

- The link token is single-use and expires after 10 minutes
- The bot always replies ephemerally during registration to protect the link
- After linking, the `discord_user_id → fitcore_user_id` mapping is stored in the FitCore database
- A paid subscription tier may be introduced in future to gate bot access — the account requirement is the foundation for this

### 4.2 Unregister

`/unregister` — unlinks the Discord account from the FitCore account. The user's FitCore data is not deleted.

---

## 5. Commands

### 5.1 Command Reference

| Command          | Description                                      |
| ---------------- | ------------------------------------------------ |
| `/register`      | Link Discord account to FitCore account          |
| `/unregister`    | Unlink accounts                                  |
| `/log-workout`   | Log a workout session                            |
| `/log-exercise`  | Add an exercise to today's open session          |
| `/log-nutrition` | Log a meal or food entry                         |
| `/log-weight`    | Log bodyweight                                   |
| `/goals`         | View active goals and progress                   |
| `/summary`       | View today's nutrition and workout summary       |
| `/pb`            | Look up a personal best for an exercise          |
| `/leaderboard`   | View the current weekly leaderboard              |
| `/config`        | Configure server-level bot settings (admin only) |
| `/help`          | Show command list with descriptions              |

---

### 5.2 Command Specifications

---

#### `/register`

Links the user's Discord account to their FitCore account via a one-time web flow.

**Parameters**: None

**Response**: Ephemeral message with a time-limited link

---

#### `/log-workout`

Logs a complete workout session or opens a session for exercise-by-exercise logging.

**Parameters**:

| Parameter          | Type    | Required | Notes                                                          |
| ------------------ | ------- | -------- | -------------------------------------------------------------- |
| `title`            | string  | No       | e.g. "Monday Power Session"                                    |
| `modality`         | choice  | Yes      | `strength`, `cardio`, `mobility`, `skill`, `hybrid`            |
| `duration_minutes` | integer | No       |                                                                |
| `notes`            | string  | No       | Free text, e.g. "felt strong, good bar speed"                  |
| `rpe`              | integer | No       | 1–10 overall session RPE                                       |
| `goal`             | string  | No       | Link to a goal by name (autocomplete from user's active goals) |

**Behaviour**:

- Creates a workout session in the FitCore API
- Returns a confirmation embed with session summary
- Session stays "open" for 2 hours, allowing `/log-exercise` to append exercises to it
- After 2 hours, session is automatically closed

**Example response embed**:

```
✅ Workout Logged
─────────────────────────
🏋️ Monday Power Session
📅 Monday 29 March 2026
⏱️ 75 minutes  |  💪 Strength  |  RPE 8
─────────────────────────
Session is open — use /log-exercise to add exercises
```

---

#### `/log-exercise`

Adds an exercise entry to the current open workout session. Designed to be used multiple times during a session. Uses a two-step flow: slash command parameters capture exercise-level data, then a Discord modal captures per-set data.

**Step 1 — Slash command parameters**:

| Parameter          | Type    | Required | Notes                                             |
| ------------------ | ------- | -------- | ------------------------------------------------- |
| `exercise`         | string  | Yes      | Autocomplete from Exercise Library                |
| `rpe`              | number  | No       | Per-exercise RPE (1–10, supports halves e.g. 7.5) |
| `duration_seconds` | integer | No       | For timed exercises (cardio, planks etc.)         |
| `distance_km`      | number  | No       | For cardio exercises                              |
| `notes`            | string  | No       | Free text coaching notes or cues                  |

**Step 2 — Modal (pop-up form)**:

After submitting the slash command, a modal appears with a multi-line text area for set data. Each line represents one set.

**Set notation format**:

```
weightxreps        → working set    e.g. 100x5
weightxrepsw       → warmup set     e.g. 60x5w
```

**Modal example**:

```
┌─────────────────────────────────────┐
│ Log Sets — Back Squat               │
│                                     │
│ Enter one set per line:             │
│ weight x reps  (e.g. 100x5)        │
│ Add 'w' for warmup  (e.g. 60x5w)  │
│                                     │
│ ┌─────────────────────────────────┐ │
│ │ 60x5w                           │ │
│ │ 80x5w                           │ │
│ │ 100x5                           │ │
│ │ 110x5                           │ │
│ │ 120x4                           │ │
│ │ 120x3                           │ │
│ └─────────────────────────────────┘ │
│                                     │
│                          [Submit]   │
└─────────────────────────────────────┘
```

**Behaviour**:

- Slash command is submitted first; modal opens immediately after
- Modal is pre-focused on the text area so the user can type immediately on mobile
- Warmup sets (suffix `w`) are stored but excluded from volume calculations
- If no open session exists, the bot replies ephemerally prompting the user to run `/log-workout` first — the modal does not open
- If a line cannot be parsed, the bot rejects the submission and tells the user exactly which line failed, leaving the modal open for correction
- On success, returns a compact confirmation embed

**Validation rules**:

| Rule                                                  | Behaviour                                                            |
| ----------------------------------------------------- | -------------------------------------------------------------------- |
| Weight must be a positive number                      | Error: "Line 2: weight must be a number greater than 0"              |
| Reps must be a positive integer                       | Error: "Line 3: reps must be a whole number"                         |
| Each line must follow `weightxreps` or `weightxrepsw` | Error: "Line 1: couldn't parse this set — use format 100x5 or 60x5w" |
| At least one set required                             | Error: "Please enter at least one set"                               |
| Maximum 20 sets per exercise                          | Error: "Maximum 20 sets per exercise"                                |

**Example confirmation embed**:

```
➕ Back Squat
─────────────────────────────────
warmup  60kg × 5
warmup  80kg × 5
────────────────
        100kg × 5
        110kg × 5
        120kg × 4
        120kg × 3
─────────────────────────────────
Working volume: 2,150kg  |  RPE 8
Added to: Monday Power Session
```

---

#### `/log-nutrition`

Logs a food or meal entry.

**Parameters**:

| Parameter  | Type    | Required | Notes                                                                  |
| ---------- | ------- | -------- | ---------------------------------------------------------------------- |
| `food`     | string  | Yes      | Free text food name                                                    |
| `calories` | integer | Yes      | kcal                                                                   |
| `protein`  | number  | Yes      | grams                                                                  |
| `carbs`    | number  | Yes      | grams                                                                  |
| `fat`      | number  | Yes      | grams                                                                  |
| `meal`     | choice  | No       | `breakfast`, `lunch`, `dinner`, `snack`, `pre_workout`, `post_workout` |

**Behaviour**:

- POSTs a nutrition entry to the FitCore API
- Returns a confirmation with the entry and running daily totals

**Example response embed**:

```
🍽️ Meal Logged — Lunch
─────────────────────────────
Chicken rice bowl
🔥 650 kcal  |  🥩 48g protein  |  🍞 72g carbs  |  🫙 14g fat

Today so far:
1,240 kcal  |  92g protein  |  118g carbs  |  34g fat
Target: 2,800 kcal  |  200g protein
```

---

#### `/log-weight`

Logs bodyweight.

**Parameters**:

| Parameter   | Type   | Required | Notes                  |
| ----------- | ------ | -------- | ---------------------- |
| `weight_kg` | number | Yes      |                        |
| `notes`     | string | No       | e.g. "morning, fasted" |

**Response**: Simple confirmation with the logged weight and a 7-day trend (up/down arrow and delta).

---

#### `/goals`

Shows the user's active goals grouped by timeframe.

**Parameters**: None

**Response**: Embed with three sections — Short Term, Mid Term, Long Term — each showing goal title, target date, and progress indicator.

---

#### `/summary`

Shows today's combined summary — nutrition totals vs targets, and today's workout if logged.

**Parameters**: None

**Response**: Single embed with nutrition macros, calorie progress bar (text-based), and workout summary if a session was logged today.

---

#### `/pb`

Looks up the user's personal best for a given exercise.

**Parameters**:

| Parameter  | Type   | Required | Notes                              |
| ---------- | ------ | -------- | ---------------------------------- |
| `exercise` | string | Yes      | Autocomplete from Exercise Library |

**Response**: Shows the best set ever logged for that exercise (heaviest weight × reps), with the date it was set.

---

#### `/config`

Server-level configuration command. Only accessible to users with the Discord **Administrator** or **Manage Server** permission.

**Parameters**:

| Parameter            | Type   | Required | Notes                                                      |
| -------------------- | ------ | -------- | ---------------------------------------------------------- |
| `leaderboard_metric` | choice | No       | `volume`, `sessions`, `protein_consistency`, `cardio_kcal` |

**Leaderboard metric options**:

| Value                 | Description                                                                               |
| --------------------- | ----------------------------------------------------------------------------------------- |
| `volume`              | Total working volume (sets × reps × weight kg) across all strength sessions. **Default.** |
| `sessions`            | Total number of workout sessions logged                                                   |
| `protein_consistency` | Number of days protein target was met                                                     |
| `cardio_kcal`         | Total kcal burned across cardio sessions                                                  |

**Behaviour**:

- Settings are stored per Discord guild (server) in the FitCore database
- Changes take effect on the next leaderboard post
- Responds ephemerally confirming the updated setting

**Example response**:

```
⚙️ Server config updated
─────────────────────────
Leaderboard metric: Sessions logged
Takes effect from the next leaderboard post.
```

---

#### `/leaderboard`

Shows the current week's leaderboard for the server. Only users who have registered and logged at least one session this week appear.

**Parameters**: None

**Response**: Embed showing ranked users by total weekly volume (or another configurable metric — see Section 6).

---

### 5.3 Autocomplete Behaviour

The following parameters use Discord's autocomplete feature, querying the FitCore API as the user types:

- `exercise` in `/log-exercise` and `/pb` — searches the global Exercise Library + user's custom exercises
- `goal` in `/log-workout` — searches the user's active goals

Autocomplete results are fetched from the FitCore API with a debounced search query.

---

## 6. Proactive Posts (Bot-Initiated Messages)

The bot posts to designated channels on a schedule, unprompted by user commands. These are powered by a cron job running alongside the bot process.

### 6.1 Weekly Leaderboard

**Channel**: `#leaderboard`  
**Schedule**: Every Sunday at 8:00pm (user's local server time — default UTC)  
**Trigger**: Cron job calls FitCore API for all registered users' weekly stats

**Leaderboard metrics (v1)**:

| Metric             | Description                                                |
| ------------------ | ---------------------------------------------------------- |
| 🏋️ Total Volume    | Sum of (sets × reps × weight) across all strength sessions |
| 📅 Sessions Logged | Number of workout sessions logged                          |
| 🔥 Calories Burned | If tracked — total kcal from cardio sessions               |
| 🥩 Protein Hit     | Days where protein target was met                          |

**Display**: Single embed with a ranked list. Top 3 get medal emojis (🥇🥈🥉). Only users who logged at least one session that week appear.

**Example**:

```
🏆 FitCore Week 13 Leaderboard
Week of 23–29 March 2026
─────────────────────────────────
🥇 Christian     — 24,500kg volume  |  5 sessions
🥈 Alex          — 18,200kg volume  |  4 sessions
🥉 Jamie         — 12,800kg volume  |  3 sessions
─────────────────────────────────
Top protein consistency: Christian (6/7 days)
💪 PR this week: Alex — Deadlift 180kg × 3
```

### 6.2 Weekly PR Highlight

**Channel**: `#leaderboard`  
**Schedule**: Included in the Sunday leaderboard post  
**Logic**: Scans all workout logs from the past 7 days for any exercise where the logged weight × reps exceeds the previous best. Posts the single biggest PR of the week.

### 6.3 Monday Motivation (Optional, v2)

**Channel**: `#general` or `#workouts`  
**Schedule**: Monday 7:00am  
**Content**: Reminds users of their active goals and this week's planned sessions from their active programme (if linked)

---

## 7. API Integration

### 7.1 FitCore API Endpoints Used

| Bot Action            | FitCore Endpoint                                              |
| --------------------- | ------------------------------------------------------------- |
| Register user         | `POST /api/v1/discord/link` (new endpoint)                    |
| Unregister            | `DELETE /api/v1/discord/link`                                 |
| Log workout session   | `POST /api/v1/users/{id}/workouts`                            |
| Log exercise          | `PATCH /api/v1/users/{id}/workouts/{workout_id}`              |
| Log nutrition         | `POST /api/v1/users/{id}/nutrition/entries`                   |
| Log weight            | `POST /api/v1/users/{id}/metrics/weight`                      |
| Get goals             | `GET /api/v1/users/{id}/goals?status=active`                  |
| Get daily summary     | `GET /api/v1/users/{id}/nutrition/summary?date=today`         |
| Get personal best     | `GET /api/v1/users/{id}/workouts/pb?exercise_id=...`          |
| Exercise autocomplete | `GET /api/v1/exercises?search=...`                            |
| Leaderboard data      | `GET /api/v1/discord/leaderboard?guild_id=...` (new endpoint) |

### 7.2 New API Endpoints Required

The following endpoints need to be added to the FitCore API to support the Discord bot:

**`POST /api/v1/discord/link`**  
Creates a pending link token. Called when user runs `/register`. Returns a short-lived token and a web URL.

**`GET /api/v1/discord/link/callback?token=...`**  
Called from the web UI after the user authenticates. Stores the `discord_user_id → fitcore_user_id` mapping.

**`DELETE /api/v1/discord/link`**  
Removes the Discord link for the authenticated user.

**`GET /api/v1/discord/leaderboard`**  
Returns aggregated weekly stats for all users in a given Discord guild (server). Requires the bot to authenticate with an internal service token, not a user token. Returns only data for users who have opted in by registering.

**`GET /api/v1/users/{id}/workouts/pb`**  
Returns the personal best set for a given exercise for the user. Query param: `exercise_id`.

**`POST /api/v1/users/{id}/metrics/weight`**  
Logs a bodyweight entry.

### 7.3 Bot Authentication to the API

The bot authenticates to the FitCore API using an internal service token (`FITCORE_API_INTERNAL_SECRET`) for system-level calls (leaderboard, lookup by discord_user_id). For user-scoped calls, the bot resolves the `discord_user_id` to a `fitcore_user_id` and makes requests on behalf of that user using a stored access token or a delegated service call.

> **Implementation note**: The simplest approach in v1 is for the bot to use a single internal service token for all API calls, passing the resolved `fitcore_user_id` as a parameter. This avoids OAuth token management per Discord user. This is acceptable for a private/trusted server. For a public bot, per-user OAuth would be required.

---

## 8. Error Handling

| Scenario                                    | Bot Response                                                                                                                                   |
| ------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------- |
| User not registered                         | Ephemeral: "❌ You need a FitCore account to use this bot. Sign up at https://fitcore.app/signup — then run `/register` to link your account." |
| API timeout / error                         | Ephemeral: "Something went wrong connecting to FitCore. Try again in a moment."                                                                |
| No open workout session for `/log-exercise` | Ephemeral: "No open workout session. Run `/log-workout` to start one first."                                                                   |
| Invalid field values                        | Discord handles this natively via slash command parameter types                                                                                |
| Registration link expired                   | Web page: "This link has expired. Go back to Discord and run `/register` again."                                                               |
| Community command used in DM                | Ephemeral: "This command only works in a server. Join a FitCore server to use leaderboards and community features."                            |

All error responses are ephemeral (only visible to the user who triggered the command).

---

## 9. Privacy & Data

- Only users who run `/register` have their data included in leaderboards. Opt-in, not opt-out.
- The bot never posts a user's personal data into a public channel without their initiation. Confirmation messages from logging commands are posted publicly only in the relevant channel (e.g. `#workouts`), which is visible to all server members. If a user wants private logging, they can DM the bot instead.
- The `discord_user_id` is stored in the FitCore database only to resolve identity. It is not exposed via any API response.

---

## 10. Phased Delivery

### Phase 1 — Core Logging (Week 1–2)

- [ ] Bot scaffolding with discord.js
- [ ] `/register` and `/unregister` with token-based web linking
- [ ] `/log-workout` — creates session
- [ ] `/log-exercise` — appends to open session
- [ ] `/log-nutrition` — logs meal entry
- [ ] `/log-weight` — logs bodyweight
- [ ] Basic confirmation embeds for all logging commands
- [ ] New FitCore API endpoints: link, callback, weight

### Phase 2 — Read Commands (Week 3)

- [ ] `/goals` — active goals list
- [ ] `/summary` — daily nutrition + workout summary
- [ ] `/pb` — personal best lookup
- [ ] Exercise autocomplete on `/log-exercise` and `/pb`
- [ ] Goal autocomplete on `/log-workout`

### Phase 3 — Community Features (Week 4)

- [ ] `/leaderboard` — on-demand weekly leaderboard
- [ ] Sunday cron job — automated leaderboard post to `#leaderboard`
- [ ] PR detection and highlight in leaderboard post
- [ ] Leaderboard API endpoint on FitCore

### Phase 4 — Polish (Week 5+)

- [ ] Monday motivation post with active programme sessions
- [ ] Session open/close timeout handling
- [ ] DM-based private logging option
- [ ] Streak tracking and consistency badges in leaderboard

---

## 11. File Structure (Suggested)

```
fitcore-discord-bot/
├── .env
├── package.json
├── index.js                  ← bot entry point, event handlers
├── deploy-commands.js        ← registers slash commands with Discord API (run once)
├── commands/
│   ├── register.js
│   ├── unregister.js
│   ├── log-workout.js
│   ├── log-exercise.js
│   ├── log-nutrition.js
│   ├── log-weight.js
│   ├── goals.js
│   ├── summary.js
│   ├── pb.js
│   ├── leaderboard.js
│   ├── config.js
│   └── help.js
├── api/
│   └── fitcore.js            ← all FitCore API calls centralised here
├── utils/
│   ├── embeds.js             ← Discord embed builders
│   ├── auth.js               ← discord_user_id → fitcore_user_id resolution
│   └── formatters.js         ← number and date formatting helpers
└── cron/
    └── leaderboard.js        ← scheduled leaderboard post
```

---

## 12. Open Questions

| #   | Question                                                                                                                                                                                                                                                                     | Priority |
| --- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------- |
| 1   | ~~Should logging confirmations post to the relevant channel publicly, or always be ephemeral?~~ **Decided: all logging confirmations are ephemeral. Only the user who logged can see the response.**                                                                         | Resolved |
| 2   | ~~What is the primary leaderboard metric — volume, sessions logged, or configurable per server?~~ **Decided: configurable per server. Server admin sets the primary metric via a `/config` command. Default is total weekly volume.**                                        | Resolved |
| 3   | ~~Should the bot support DM-based logging as well as channel-based?~~ **Decided: yes. All logging commands work identically in DMs. Leaderboard and community commands are server-only.**                                                                                    | Resolved |
| 4   | ~~Do all server members need a FitCore account, or can the bot support mixed registered/unregistered servers?~~ **Decided: a FitCore account is required to use the bot. Unregistered users receive a prompt to sign up. A paid subscription tier may gate this in future.** | Resolved |

---

## Changelog

| Version | Date       | Author    | Notes                                                                                                                                                       |
| ------- | ---------- | --------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1.3     | 2026-03-29 | Christian | Resolved all open questions: DM logging supported for all logging commands; FitCore account mandatory with future paid tier note; all open questions closed |
| 1.2     | 2026-03-29 | Christian | Resolved open questions 1 & 2: logging confirmations are ephemeral; leaderboard metric is configurable per server via `/config` command                     |
| 1.1     | 2026-03-29 | Christian | Updated `/log-exercise` to modal-based per-set input with warmup set notation; removed resolved open question                                               |
| 1.0     | 2026-03-29 | Christian | Initial draft                                                                                                                                               |
