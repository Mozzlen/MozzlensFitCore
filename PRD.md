# FitCore — Product Requirements Document & Steering Guide

**Version**: 1.0  
**Status**: Draft  
**Last Updated**: 2026-03-28  
**Author**: Christian

---

## 1. Vision & Purpose

FitCore is an API-first health and fitness tracking platform that gives users a unified system to log workouts, follow structured training programmes, track nutrition, and manage short, medium, and long-term fitness goals.

The product is built on a clean, well-documented RESTful API as the canonical source of truth. All user-facing experiences — a web app, a mobile app, and any future surfaces — are consumers of this API. This separation of concerns ensures the core logic and data model remains consistent regardless of how or where users interact with the product.

### 1.1 Core Design Principles

**API-first**: Every product capability is exposed via the API before any UI is built. The UI is a client, not the source of truth.

**Flexibility over rigidity**: The workout and training models must accommodate any modality — powerlifting, cycling, yoga, running, HIIT — without requiring custom-casing each one.

**Progressive complexity**: Simple to start with. Nutrition begins with calories and macros. Workout logging begins with sets and reps. Complexity layers in only when needed.

**Goal-anchored**: Every feature connects back to goals. Workouts, programmes, and nutrition entries should all be traceable to goal progress.

**Multi-UI ready**: Data models and API contracts are designed with multiple consumers in mind. No assumptions about screen size, interaction pattern, or platform.

---

## 2. Target User

FitCore is for the self-directed fitness enthusiast who has outgrown simple step-counters or single-sport apps and wants one system that reflects how they actually train — which is often across multiple modalities, with structured plans, and with clear goals in mind.

**Primary persona**: An athlete with a mixed training background (e.g. strength + endurance + mobility) who wants to track progress across modalities and align it with concrete goals.

**Secondary persona**: A general fitness user who wants a clean interface to log activity and calories without being overwhelmed by complexity.

---

## 3. Product Scope

### 3.1 In Scope — v1.0

| Module                     | Description                                                                             |
| -------------------------- | --------------------------------------------------------------------------------------- |
| Goal Tracker               | Create and manage short, mid, and long-term goals with timeframes and progress tracking |
| Workout Logger             | Log workouts across all training modalities with flexible schema                        |
| Training Programme Creator | Build structured plans, assign to goals, and track adherence                            |
| Nutrition Tracker          | Log daily calorie intake and macronutrients (protein, fat, carbs)                       |
| User & Auth                | Account management, authentication, and multi-device session handling                   |

### 3.2 Out of Scope — v1.0 (Future Consideration)

- Barcode/food database scanning for nutrition logging
- Social features (sharing, challenges, leaderboards)
- Wearable / device integrations (Garmin, Apple Watch, Whoop)
- Micronutrient and fibre tracking (architecture should allow future extension)
- AI-generated programme suggestions
- Coaching / multi-user management

---

## 4. Modules — Functional Requirements

---

### 4.1 Goal Tracker

Goals are the top-level organising entity in FitCore. All other modules can be linked to one or more goals.

#### 4.1.1 Goal Properties

| Field                  | Type              | Notes                                                                             |
| ---------------------- | ----------------- | --------------------------------------------------------------------------------- |
| `id`                   | UUID              | Auto-generated                                                                    |
| `title`                | string            | Short, user-defined label                                                         |
| `description`          | string (optional) | Free text for more context                                                        |
| `category`             | enum              | `strength`, `endurance`, `body_composition`, `skill`, `health`, `habit`, `custom` |
| `timeframe`            | enum              | `short_term` (≤4 weeks), `mid_term` (4–16 weeks), `long_term` (>16 weeks)         |
| `target_date`          | date (optional)   | Specific deadline if applicable                                                   |
| `metric`               | object (optional) | A measurable target, e.g. `{ value: 100, unit: "kg", metric_type: "lift" }`       |
| `status`               | enum              | `active`, `achieved`, `paused`, `abandoned`                                       |
| `linked_programme_ids` | array[UUID]       | Training programmes contributing to this goal                                     |
| `created_at`           | timestamp         |                                                                                   |
| `updated_at`           | timestamp         |                                                                                   |

#### 4.1.2 Functional Behaviours

- Users can have any number of active goals simultaneously.
- Goals can be updated at any point — including the target date and metric.
- Goal status transitions: `active → achieved`, `active → paused`, `active → abandoned`, `paused → active`.
- Progress is calculated from linked programmes (adherence %) and/or manual check-ins.
- Goals surface prominently in the dashboard, grouped by timeframe.

---

### 4.2 Workout Logger

The Workout Logger is the most flexible module. It must support any training modality without hard-coding sport-specific schemas. This is achieved through a composable exercise entry model.

#### 4.2.1 Modality Support (non-exhaustive)

| Category      | Examples                                                                          |
| ------------- | --------------------------------------------------------------------------------- |
| Strength      | Barbell lifts, dumbbell work, machine training, power training (cleans, snatches) |
| Cardio        | Running, cycling, rowing, swimming, HIIT                                          |
| Mobility      | Yoga, stretching, foam rolling, physiotherapy                                     |
| Skill / Sport | Wakeboarding, climbing, martial arts, gymnastics                                  |
| Hybrid        | Circuit training, CrossFit-style workouts                                         |

#### 4.2.2 Workout Session

| Field                 | Type                   | Notes                                               |
| --------------------- | ---------------------- | --------------------------------------------------- |
| `id`                  | UUID                   |                                                     |
| `user_id`             | UUID                   |                                                     |
| `title`               | string (optional)      | e.g. "Monday Power Session"                         |
| `date`                | date                   |                                                     |
| `start_time`          | timestamp (optional)   |                                                     |
| `end_time`            | timestamp (optional)   |                                                     |
| `duration_minutes`    | integer (optional)     | Can be derived or manually entered                  |
| `modality`            | enum                   | `strength`, `cardio`, `mobility`, `skill`, `hybrid` |
| `location`            | string (optional)      | e.g. "Home gym", "Outdoor track"                    |
| `notes`               | string (optional)      | Free text                                           |
| `perceived_exertion`  | integer (optional)     | RPE 1–10                                            |
| `linked_programme_id` | UUID (optional)        | If logged against a programme session               |
| `linked_goal_ids`     | array[UUID] (optional) |                                                     |
| `exercises`           | array[Exercise Entry]  | See below                                           |

#### 4.2.3 Exercise Entry (composable schema)

Each exercise within a session uses a composable data model with optional fields. Only relevant fields are populated per modality.

| Field              | Type               | Notes                             |
| ------------------ | ------------------ | --------------------------------- |
| `id`               | UUID               |                                   |
| `exercise_id`      | UUID               | References Exercise Library       |
| `exercise_name`    | string             | Denormalised for display          |
| `order`            | integer            | Position in session               |
| `sets`             | array[Set]         | For strength / power work         |
| `duration_seconds` | integer (optional) | For timed efforts                 |
| `distance_meters`  | float (optional)   | For cardio                        |
| `distance_unit`    | enum               | `m`, `km`, `miles`                |
| `pace`             | string (optional)  | e.g. "5:30/km"                    |
| `heart_rate_avg`   | integer (optional) | bpm                               |
| `heart_rate_max`   | integer (optional) | bpm                               |
| `power_watts`      | float (optional)   | For cycling, rowing               |
| `cadence_rpm`      | integer (optional) | For cycling                       |
| `custom_fields`    | object (optional)  | Key-value pairs for anything else |
| `notes`            | string (optional)  |                                   |

#### 4.2.4 Set (for strength / power exercises)

| Field          | Type               | Notes                                              |
| -------------- | ------------------ | -------------------------------------------------- |
| `set_number`   | integer            |                                                    |
| `set_type`     | enum               | `working`, `warmup`, `dropset`, `failure`, `amrap` |
| `reps_target`  | integer (optional) | Planned                                            |
| `reps_actual`  | integer (optional) | Logged                                             |
| `weight_kg`    | float (optional)   |                                                    |
| `rpe`          | float (optional)   | 1–10, supports halves e.g. 7.5                     |
| `tempo`        | string (optional)  | e.g. "3-1-1-0"                                     |
| `rest_seconds` | integer (optional) |                                                    |
| `notes`        | string (optional)  |                                                    |

#### 4.2.5 Exercise Library

A shared, user-extensible library of exercises.

| Field           | Type            | Notes                                              |
| --------------- | --------------- | -------------------------------------------------- |
| `id`            | UUID            |                                                    |
| `name`          | string          |                                                    |
| `category`      | enum            | `strength`, `cardio`, `mobility`, `skill`, `other` |
| `equipment`     | array[string]   | e.g. `["barbell", "rack"]`                         |
| `muscle_groups` | array[string]   | e.g. `["quads", "glutes"]`                         |
| `is_custom`     | boolean         | True if user-created                               |
| `user_id`       | UUID (optional) | Only for custom exercises                          |

---

### 4.3 Training Programme Creator

Programmes are structured plans that sequence workout sessions over a defined period, linked to one or more goals.

#### 4.3.1 Programme

| Field            | Type                  | Notes                                    |
| ---------------- | --------------------- | ---------------------------------------- |
| `id`             | UUID                  |                                          |
| `user_id`        | UUID                  |                                          |
| `title`          | string                | e.g. "16-Week Wakeboarder Power Build"   |
| `description`    | string (optional)     |                                          |
| `goal_ids`       | array[UUID]           | Goals this programme serves              |
| `start_date`     | date                  |                                          |
| `end_date`       | date                  |                                          |
| `duration_weeks` | integer               | Derived from dates                       |
| `days_per_week`  | integer               |                                          |
| `status`         | enum                  | `draft`, `active`, `completed`, `paused` |
| `weeks`          | array[Programme Week] |                                          |

#### 4.3.2 Programme Week

| Field         | Type                   | Notes                                  |
| ------------- | ---------------------- | -------------------------------------- |
| `week_number` | integer                |                                        |
| `focus`       | string (optional)      | e.g. "Accumulation", "Intensification" |
| `sessions`    | array[Planned Session] |                                        |

#### 4.3.3 Planned Session

A template workout that sits inside a programme week. When a user logs a workout against a planned session, the system links them for adherence tracking.

| Field               | Type                    | Notes                                |
| ------------------- | ----------------------- | ------------------------------------ |
| `id`                | UUID                    |                                      |
| `day_of_week`       | enum                    | `monday`–`sunday` or `day_1`–`day_7` |
| `title`             | string                  | e.g. "Power + Legs"                  |
| `modality`          | enum                    | Same as Workout Session              |
| `planned_exercises` | array[Planned Exercise] |                                      |
| `notes`             | string (optional)       | Coaching cues or intent              |

#### 4.3.4 Programme Adherence

- The API exposes an adherence summary per programme: sessions planned vs logged, completion %.
- Missed sessions are flagged but do not block progression.
- Users can mark a session as `skipped` with an optional reason.

---

### 4.4 Nutrition Tracker

v1.0 nutrition tracking is intentionally simple. The schema is designed to allow future expansion (fibre, micronutrients, meal timing) without breaking changes.

#### 4.4.1 Nutrition Log Entry

| Field           | Type              | Notes                                                                           |
| --------------- | ----------------- | ------------------------------------------------------------------------------- |
| `id`            | UUID              |                                                                                 |
| `user_id`       | UUID              |                                                                                 |
| `date`          | date              |                                                                                 |
| `meal_label`    | enum (optional)   | `breakfast`, `lunch`, `dinner`, `snack`, `pre_workout`, `post_workout`, `other` |
| `food_name`     | string            | Free text in v1                                                                 |
| `calories_kcal` | float             |                                                                                 |
| `protein_g`     | float             |                                                                                 |
| `fat_g`         | float             |                                                                                 |
| `carbs_g`       | float             |                                                                                 |
| `quantity`      | float (optional)  |                                                                                 |
| `quantity_unit` | string (optional) | e.g. "g", "ml", "serving"                                                       |
| `notes`         | string (optional) |                                                                                 |
| `custom_fields` | object (optional) | Reserved for future nutrients                                                   |

#### 4.4.2 Daily Nutrition Summary

The API provides a derived daily summary endpoint:

- Total calories
- Total protein / fat / carbs
- Number of entries
- Comparison to user's daily targets (if set)

#### 4.4.3 Nutrition Targets

Users can set daily targets:

| Field           | Type  |
| --------------- | ----- |
| `calories_kcal` | float |
| `protein_g`     | float |
| `fat_g`         | float |
| `carbs_g`       | float |

---

## 5. API Design

### 5.1 Principles

- **RESTful**: Standard HTTP verbs, resource-oriented URLs, consistent response envelopes.
- **Versioned**: All endpoints prefixed `/api/v1/` to allow non-breaking iteration.
- **JSON**: All request and response bodies are `application/json`.
- **Consistent error format**: All errors return `{ "error": { "code": "...", "message": "...", "details": {} } }`.
- **Pagination**: List endpoints support cursor-based pagination via `cursor` and `limit` params.
- **Filtering**: List endpoints support common filters (date range, status, modality, goal_id, etc.).
- **Auth**: Bearer token (JWT). All endpoints require authentication unless explicitly noted.

### 5.2 Resource Hierarchy

```
/users
  /{user_id}
    /goals
      /{goal_id}
    /workouts
      /{workout_id}
    /programmes
      /{programme_id}
        /weeks
          /{week_number}
            /sessions
              /{session_id}
    /nutrition
      /entries
        /{entry_id}
      /summary        ← daily summary, query by ?date=
      /targets
    /exercises        ← user's custom exercises
      /{exercise_id}

/exercises            ← global exercise library (read-only for users)
  /{exercise_id}
```

### 5.3 Key Endpoint Reference

#### Goals

| Method   | Path                          | Description                                  |
| -------- | ----------------------------- | -------------------------------------------- |
| `GET`    | `/users/{id}/goals`           | List all goals (filter by status, timeframe) |
| `POST`   | `/users/{id}/goals`           | Create a goal                                |
| `GET`    | `/users/{id}/goals/{goal_id}` | Get a goal with progress summary             |
| `PATCH`  | `/users/{id}/goals/{goal_id}` | Update goal (status, metric, date, etc.)     |
| `DELETE` | `/users/{id}/goals/{goal_id}` | Delete a goal                                |

#### Workouts

| Method   | Path                                | Description                                    |
| -------- | ----------------------------------- | ---------------------------------------------- |
| `GET`    | `/users/{id}/workouts`              | List sessions (filter by date, modality, goal) |
| `POST`   | `/users/{id}/workouts`              | Log a new workout session                      |
| `GET`    | `/users/{id}/workouts/{workout_id}` | Get full session detail                        |
| `PATCH`  | `/users/{id}/workouts/{workout_id}` | Update session                                 |
| `DELETE` | `/users/{id}/workouts/{workout_id}` | Delete session                                 |

#### Programmes

| Method   | Path                                         | Description                        |
| -------- | -------------------------------------------- | ---------------------------------- |
| `GET`    | `/users/{id}/programmes`                     | List programmes                    |
| `POST`   | `/users/{id}/programmes`                     | Create a programme                 |
| `GET`    | `/users/{id}/programmes/{prog_id}`           | Get programme with adherence stats |
| `PATCH`  | `/users/{id}/programmes/{prog_id}`           | Update programme                   |
| `DELETE` | `/users/{id}/programmes/{prog_id}`           | Delete programme                   |
| `GET`    | `/users/{id}/programmes/{prog_id}/adherence` | Adherence summary                  |

#### Nutrition

| Method   | Path                                       | Description                                     |
| -------- | ------------------------------------------ | ----------------------------------------------- |
| `GET`    | `/users/{id}/nutrition/entries`            | List entries (filter by date range, meal_label) |
| `POST`   | `/users/{id}/nutrition/entries`            | Log a nutrition entry                           |
| `PATCH`  | `/users/{id}/nutrition/entries/{entry_id}` | Update an entry                                 |
| `DELETE` | `/users/{id}/nutrition/entries/{entry_id}` | Delete an entry                                 |
| `GET`    | `/users/{id}/nutrition/summary`            | Daily macro summary (`?date=YYYY-MM-DD`)        |
| `GET`    | `/users/{id}/nutrition/targets`            | Get daily targets                               |
| `PUT`    | `/users/{id}/nutrition/targets`            | Set daily targets                               |

#### Exercise Library

| Method | Path                    | Description                                        |
| ------ | ----------------------- | -------------------------------------------------- |
| `GET`  | `/exercises`            | Browse global library (search, filter by category) |
| `GET`  | `/users/{id}/exercises` | List user's custom exercises                       |
| `POST` | `/users/{id}/exercises` | Create a custom exercise                           |

### 5.4 Standard Response Envelope

**Success (single resource)**

```json
{
  "data": { ... },
  "meta": {}
}
```

**Success (list)**

```json
{
  "data": [ ... ],
  "meta": {
    "total": 42,
    "cursor": "abc123",
    "has_more": true
  }
}
```

**Error**

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "target_date must be in the future",
    "details": { "field": "target_date" }
  }
}
```

---

## 6. Data Model Decisions & Rationale

### 6.1 Why composable exercise entries?

Different modalities have radically different data needs. A barbell back squat needs sets, reps, and weight. A 10km run needs distance, duration, and pace. A yoga session needs duration and maybe a style tag.

Rather than building separate schemas for each modality, FitCore uses a single `exercise_entry` schema with optional fields. Clients populate only what's relevant. This means the API never needs to change when a new sport is supported — the `custom_fields` escape hatch handles truly edge-case data.

### 6.2 Why denormalise exercise_name in entries?

Workout logs are historical records. If a user renames or deletes an exercise from the library, past workout logs should remain readable. Storing the name at write time preserves this.

### 6.3 Why cursor-based pagination?

Date-ordered fitness data is frequently appended to. Offset-based pagination becomes unreliable when new records are added between pages. Cursors provide stable, consistent paging.

### 6.4 Why keep nutrition simple in v1?

Nutrition tracking can spiral into enormous complexity (food databases, barcodes, 50+ micronutrients). Forcing users through that complexity before they see value kills retention. Calories and macros cover the 80% case. The `custom_fields` field and the extensible targets model allow fibre, sodium, and other nutrients to be added in v2 without a schema migration.

---

## 7. Technical Steering

### 7.1 Recommended Stack

| Layer    | Recommendation                           | Rationale                                                             |
| -------- | ---------------------------------------- | --------------------------------------------------------------------- |
| API      | Node.js (Fastify) or Python (FastAPI)    | Both offer OpenAPI generation, fast iteration, strong ecosystem       |
| Database | PostgreSQL                               | Relational integrity, JSONB for `custom_fields`, robust query support |
| Auth     | JWT (access + refresh tokens)            | Stateless, multi-client friendly                                      |
| API Docs | OpenAPI 3.1 (auto-generated)             | Drives SDK generation and client contracts                            |
| Hosting  | Railway, Render, or Fly.io (early stage) | Low ops overhead, easy scaling                                        |
| SDK      | Auto-generated from OpenAPI spec         | Ensures web and mobile clients stay in sync                           |

### 7.2 Database Notes

- Use `JSONB` columns for `custom_fields` and `metric` objects — allows querying without enforcing a rigid schema.
- Index on `(user_id, date)` for all time-series tables (workouts, nutrition entries).
- Soft-delete pattern for user-generated content (add `deleted_at` timestamp) rather than hard deletes.

### 7.3 API Documentation

- OpenAPI spec should be generated from code, not written by hand.
- Host docs at `/docs` (Swagger UI) for development; consider Scalar or Mintlify for public docs.
- Every endpoint must have example request and response bodies.

### 7.4 Multi-UI Considerations

- **No view logic in the API**: The API returns data. It does not format, filter, or reshape data for specific UIs.
- **CORS**: Configure permissive CORS in development; lock down to registered origins in production.
- **Rate limiting**: Implement from day one — even at low limits — to establish the pattern.
- **Webhooks (future)**: Consider webhook support for real-time UI updates (e.g. new workout logged from mobile, reflected on web).

---

## 8. Phased Roadmap

### Phase 1 — Foundation (Weeks 1–6)

- [ ] User auth (register, login, token refresh)
- [ ] Goal CRUD with timeframe and status
- [ ] Workout session logging (strength + cardio to start)
- [ ] Exercise library (global + custom)
- [ ] Basic nutrition entry logging
- [ ] Daily nutrition summary endpoint
- [ ] OpenAPI spec auto-generated and hosted

### Phase 2 — Programme Layer (Weeks 7–12)

- [ ] Training programme CRUD
- [ ] Planned session structure (weeks → sessions → exercises)
- [ ] Linking workouts to planned sessions
- [ ] Adherence calculation and summary endpoint
- [ ] Goal ↔ programme linking and progress tracking

### Phase 3 — Analytics & Depth (Weeks 13–20)

- [ ] Workout history analysis (volume trends, personal bests)
- [ ] Nutrition trends (weekly averages, macro distribution)
- [ ] Goal progress dashboard data
- [ ] Nutrition daily targets vs actuals
- [ ] Programme completion reports

### Phase 4 — Platform (Weeks 21+)

- [ ] Web UI (React)
- [ ] Mobile UI (React Native)
- [ ] SDK generation from OpenAPI spec
- [ ] Wearable / file import support (Garmin, GPX, CSV)
- [ ] Fibre and extended micronutrient tracking
- [ ] Push notifications for planned session reminders

---

## 9. Open Questions

| #   | Question                                                                                                | Priority |
| --- | ------------------------------------------------------------------------------------------------------- | -------- |
| 1   | Should the Exercise Library be user-specific only, or shared/public with curation?                      | High     |
| 2   | How is progress calculated for non-measurable goals (e.g. "get better at yoga")? Manual check-ins only? | High     |
| 3   | Will the programme creator support auto-progression (e.g. increase weight when rep target is hit)?      | Medium   |
| 4   | Should nutrition entries support multi-ingredient meals / recipes in v2?                                | Medium   |
| 5   | What is the MVP scope for the web vs mobile UI — same feature set or different?                         | Medium   |
| 6   | Should workouts support supersets / circuits with explicit exercise grouping?                           | Low      |

---

## 10. Glossary

| Term                | Definition                                                                                    |
| ------------------- | --------------------------------------------------------------------------------------------- |
| **Goal**            | A user-defined outcome with a timeframe and optional measurable metric                        |
| **Workout Session** | A logged instance of physical activity, containing one or more exercise entries               |
| **Exercise Entry**  | A single exercise within a workout session, with modality-appropriate data                    |
| **Set**             | A discrete effort within a strength exercise (reps, weight, RPE)                              |
| **Programme**       | A structured multi-week training plan composed of planned sessions                            |
| **Planned Session** | A template workout within a programme that a logged workout can be matched to                 |
| **Adherence**       | The ratio of completed sessions to planned sessions within a programme                        |
| **Modality**        | The category of physical activity (strength, cardio, mobility, skill, hybrid)                 |
| **Nutrition Entry** | A single food or meal log with calorie and macro data                                         |
| **Daily Targets**   | User-set daily calorie and macro goals used for comparison in nutrition summaries             |
| **RPE**             | Rate of Perceived Exertion — a 1–10 scale of workout intensity                                |
| **Custom Fields**   | A flexible key-value store on exercise entries and nutrition entries for future extensibility |

---

_This document is a living spec. Major structural changes require a version bump. Minor clarifications and additions can be made inline with a note in the changelog below._

---

## Changelog

| Version | Date       | Author    | Notes         |
| ------- | ---------- | --------- | ------------- |
| 1.0     | 2026-03-28 | Christian | Initial draft |
