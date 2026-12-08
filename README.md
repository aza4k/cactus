# Cactus

Cactus is an anti-fraud detective game for corporate security training. Employees investigate realistic phishing emails, spoofed phone calls, altered wire transfers, and forged invoices, then decide whether they are dealing with a colleague or a scammer.

The client runs on Android and the web via Flutter. The backend runs on Django 5.2, Django REST Framework, and Django Channels (Daphne ASGI). All content and UI ship in Uzbek, Russian, and English.

## Features

- **Four investigation channels:** email/SMS inspection, phone vishing transcripts, wire transfer verification, and document forensics.
- **Character skills (0 to 50):** Awareness, Intuition, Speed, and Resilience grow from player actions during cases. Reaching milestone levels grants active tools such as 10-second timer freeze, behavioral hints, instant verification, and reduced timer drain under pressure.
- **City Reputation (0 to 100):** a weighted standing calculated every 24 hours from verdict accuracy (35%), scenario difficulty (25%), 30-day consistency (20%), clue thoroughness (10%), and group participation (10%). Higher reputation opens expert cases and seasonal boss scenarios.
- **Achievements:** 11 milestones spanning Common to Mythic tiers, with PNG card export and organization-wide activity feeds.
- **Group deduction table (Arena):** a 4-player Mafia-style audit round over WebSockets where participants compare alibis, question suspects, run a single terminal check, and vote to expose the insider threat.
- **Live voice call drills & companion:** spoken vishing practice with neural speech synthesis (`edge-tts` and optional Gemini TTS) plus an in-app security assistant for checking suspicious messages or screenshots.
- **Organization analytics:** department-level skill averages and readiness metrics via Django Unfold and the team analytics endpoint.

## Repository Layout

```text
cactus-app/
├── backend/                # Django 5.2 + DRF + Channels API & HR admin portal
│   ├── apps/
│   │   ├── accounts/       # JWT auth, organizations, departments, account deletion
│   │   ├── companion/      # Security assistant, message/image scam checks, energy tank
│   │   ├── gameplay/       # Case sessions, verification tools, verdict scoring
│   │   ├── progression/    # Skills, perks, synergies, reputation, leaderboards, trophies
│   │   ├── scenarios/      # Progressive 3-language curriculum, daily case, seasonal boss
│   │   ├── tournaments/    # WebSocket Mafia deduction lobbies
│   │   └── voice_sim/      # Live phone call drills and neural TTS cache
│   ├── cactus_core/        # Settings, ASGI/WSGI entrypoints, health & privacy routes
│   ├── Dockerfile
│   └── docker-compose.yml
└── mobile/                 # Flutter client (Android & Web)
    ├── lib/
    │   ├── core/           # API client, Riverpod state, audio, localization, theme
    │   └── features/       # Auth, calibration, home, investigation, arena, rankings, profile
    ├── android/            # Android Gradle setup (minSdk 24, targetSdk 36)
    └── store/              # Play Store listing copy and graphics
```

## Quickstart

### 1. Backend (local SQLite + in-memory channels)

Requires Python 3.12+.

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# Edit .env and set DJANGO_DEBUG=true for local development

python manage.py migrate
python manage.py seed_cactus
python manage.py runserver 127.0.0.1:8000
```

Without external LLM keys, the server uses its built-in scripted dialogue engine and Microsoft Edge neural voices. Set `GEMINI_API_KEY` or `OPENROUTER_API_KEY` in `backend/.env` to enable live dialogue generation.

### 2. Mobile & Web Client

Requires Flutter 3.27+ (Dart 3.6+).

```bash
cd mobile
flutter pub get

# Run in browser against local backend
flutter run -d web-server --web-port 8765 --dart-define=API_BASE_URL=http://127.0.0.1:8000

# Run on Android emulator (10.0.2.2 maps to host localhost)
flutter run --dart-define=API_BASE_URL=http://10.0.2.2:8000

# Build release Android App Bundle
cp dart_defines.example.json dart_defines.json   # fill in API_BASE_URL and GOOGLE_SERVER_CLIENT_ID
flutter build appbundle --release --dart-define-from-file=dart_defines.json
```

## Production Deployment (Docker)

`backend/docker-compose.yml` starts PostgreSQL 16, Redis 7, and the Daphne ASGI server.

```bash
cd backend
cp .env.example .env
```

Set at minimum these variables in `backend/.env`:

- `DJANGO_DEBUG=false`
- `DJANGO_SECRET_KEY` (generate with `python3 -c "import secrets; print(secrets.token_urlsafe(50))"`)
- `DJANGO_ALLOWED_HOSTS=api.your-domain.com`
- `DJANGO_CSRF_TRUSTED_ORIGINS=https://api.your-domain.com`
- `POSTGRES_PASSWORD=<strong-password>`
- `DJANGO_ADMIN_URL=<custom-admin-path>/`

Then launch the stack behind a TLS-terminating reverse proxy (Nginx, Caddy, or a cloud load balancer):

```bash
docker compose up -d --build
```

 Health probes run at `GET /health/`. Public Google Play compliance pages are served at `/privacy/` and `/account/delete/`.

## Testing & Verification

Run the backend test suite and production deployment checks:

```bash
cd backend
.venv/bin/python manage.py test
DJANGO_DEBUG=false DJANGO_SECRET_KEY=check-only DJANGO_ALLOWED_HOSTS=api.example.com \
  .venv/bin/python manage.py check --deploy --fail-level ERROR
```

Run static analysis on the Flutter client:

```bash
cd mobile
flutter analyze --no-fatal-infos
```

## Security Notes

- Never commit `.env` files, SQLite databases, or Android signing keys (`key.properties`, `*.jks`, `*.keystore`).
- When `DJANGO_DEBUG=false`, Django enforces `DJANGO_SECRET_KEY`, HSTS, secure cookies, `X-Frame-Options: DENY`, and JSON-only DRF rendering, and disables public OpenAPI schema routes unless `API_DOCS_ENABLED=true`.
- WebSocket lobby connections require a valid JWT access token and verify room membership before accepting messages.

## License

Released under the [MIT License](LICENSE).
