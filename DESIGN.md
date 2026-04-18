# Design Document — Ti Sei Allenato Oggi?

## Concept

A fitness accountability and social app. Users log workouts, track streaks, earn badges, and share progress with friends.

## Key Design Decisions

### Activity Input
- **Manual input only for MVP.** No third-party integrations during initial build.
- **Strava integration planned.** Strava OAuth + webhooks validated (1 user confirmed working). Awaiting Strava API expanded access approval for multi-user support.
- **Provider abstraction.** Activities carry a `provider` field (`manual`, `strava`, ...) so future integrations slot in without schema changes.
- Garmin, Zwift, and other platforms deferred — their APIs require formal partnership agreements.

### Authentication
- **Session-based auth.** Simple cookie sessions via `SessionMiddleware`. No JWT for MVP.
- **Open registration.** Anyone with the URL can sign up. URL shared privately with invitees rather than building an invite system.
- Users identified by a unique **handle** (e.g. `@stefano`) used for friend discovery.

### Social Graph
- **Explicit friend requests by handle.** User searches a handle, sends a request.
- **Mutual confirmation required.** Recipient must accept before any mutual visibility is granted.
- **Visibility rule:** Activities and stats are only visible between accepted friends and oneself.

### Streaks
- Calculated on the fly from the `Activity` table — not stored.
- A streak = consecutive calendar days with at least one logged activity.
- Two streak values tracked: **current streak** and **longest streak** (all-time personal record).

### Rewards
- **MVP reward:** A badge showing the number of days in the user's longest streak ever.
- Badge is granted (recorded in `Reward` table) when a new personal longest-streak record is set.
- Reward type stored as string (e.g. `streak_7`, `streak_30`) for extensibility.

### Data Layer
- **SQLite for MVP.** Simple, zero-ops, sufficient for ~3 users.
- SQLAlchemy ORM for model definitions and queries.
- Designed to migrate to Postgres without model changes when scaling.

### UI
- Plain HTML returned directly from FastAPI endpoints. No JavaScript framework, no template engine.
- No styling investment during MVP — functionality first.

## Data Models

| Model | Key Fields |
|---|---|
| `User` | id, handle, email, name, hashed_password, created_at |
| `Activity` | id, user_id, sport_type, date, duration_min, distance_km, notes, provider |
| `FriendRequest` | id, from_user_id, to_user_id, status (`pending`/`accepted`) |
| `Reward` | id, user_id, type, earned_at |

## API Surface

| Method | Path | Description |
|---|---|---|
| POST | `/register` | Create account |
| POST | `/login` | Start session |
| GET | `/logout` | End session |
| POST | `/activities` | Log an activity |
| GET | `/activities` | Own activity list |
| GET | `/social/feed` | Friends' recent activities |
| GET | `/social/leaderboard` | Streak rankings among friends |
| POST | `/friends/request/{handle}` | Send friend request |
| POST | `/friends/accept/{id}` | Accept friend request |

## File Structure

```
├── main.py          # App init, middleware, router registration
├── database.py      # SQLAlchemy engine and session setup
├── models.py        # ORM models
├── routers/
│   ├── auth.py      # Register, login, logout
│   ├── activities.py# Log and view activities
│   └── social.py    # Feed, leaderboard, friend requests
├── pyproject.toml
├── .env
└── DESIGN.md
```

## Out of Scope for MVP

- Mobile app or PWA
- Push notifications
- Activity comments or kudos
- Challenges between friends
- Admin panel
- Email verification
- Password reset
