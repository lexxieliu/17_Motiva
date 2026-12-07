# Motiva

Motiva helps college students turn a learning goal and its immediate barrier into one manageable next action, then reflect on how it went. Built with Django, SQLite, and Google Gemini.

## Implemented features

- Sign-in and sign-out with Django's built-in accounts. Personal pages require sign-in.
- **Check-in:** enter a goal, a barrier, confidence, importance, and demand ratings (1–5), and available minutes (1–180). Invalid input shows errors and saves nothing.
- **AI action planning:** a valid check-in is sent to Google Gemini, which suggests one next action with a strategy and rationale. The suggestion is labeled as AI-generated, and the user can edit it before saving. If the AI is unavailable, a rule-based suggestion is used.
- **Reflection:** record whether the action was completed, partly completed, or not started, with optional notes. Each check-in has one reflection; later edits update it.
- **History:** the user's own check-ins, newest first, with goal, action, date, and outcome or "No reflection yet". Includes a goal search.
- **Data and privacy controls:** filter history by outcome or suggestion source, view account counts, retrieve paginated personal JSON history, and delete a check-in with its reflection after confirmation.
- Each user can see and change only their own records.

## Run locally

Requires Python 3.12 or later. Open a terminal in the folder containing `manage.py`.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env   # then add your GEMINI_API_KEY
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

On Windows PowerShell, activate the environment with `.venv\Scripts\Activate.ps1`.

- **Dependencies:** listed in `requirements.txt` (Django 5.2.18, google-genai, python-dotenv).
- **Database:** `migrate` creates a local SQLite file, `db.sqlite3`, which is not committed.
- **Local user:** `createsuperuser` prompts for a username and password of your choice. Public registration is not included.
- **Configuration:** set `GEMINI_API_KEY` (and optionally `GEMINI_MODEL`) in `.env`, which is gitignored. Without a key, the app runs with rule-based suggestions. `DJANGO_SECRET_KEY` can be set as an environment variable; otherwise a local development key is used.

Open <http://127.0.0.1:8000/> and sign in.

## Main routes

| Route | Name | Purpose |
| --- | --- | --- |
| `/` | | Redirects to a new check-in |
| `/accounts/login/` | `login` | Sign in |
| `/accounts/logout/` | `logout` | Sign out (navigation button) |
| `/checkins/new/` | `checkin_create` | Save a check-in |
| `/checkins/<id>/` | `checkin_detail` | View the check-in and edit its action |
| `/checkins/<id>/reflect/` | `reflection_edit` | Save or update the reflection |
| `/history/` | `history_list` | View and search past check-ins |
| `/api/history/` | `history_api` | Filtered, paginated personal JSON history |
| `/checkins/<id>/delete/` | `checkin_delete` | Confirm and delete an owned entry and reflection |

## AI status

**Integrated.** Suggestions come from Gemini Flash-Lite (with a backup model), with validation and a rule-based fallback. See [README_AI.md](README_AI.md).

## Live prototype

https://motiva-team17-ashley.onrender.com — sign-in required. Demo login details are shared privately with the team/instructor. The free instance can take roughly a minute to wake; the database expires January 5, 2027.

## Verification

Run `python manage.py test motiva` (27 tests). Run `python scripts/evaluate_a4.py` for five synthetic offline workflows in a temporary database. This produces workflow scores, not AI semantic quality scores. For live outputs, configure a working Gemini model/key and run `python scripts/evaluate_a4.py --live --output docs/evaluation_live.json`; review the actual output quality separately. Live model availability and public deployment remain to be verified.

## History API

Authenticated GET `/api/history/` returns personal `results`, filtered `count`, `page`, `page_size`, `has_next`, and overall account `summary`. Query parameters: `q` (goal search), `source` (`ai` or `rule`), `outcome` (`completed`, `partial`, `not_started`, or `pending`), `page` (minimum 1), and `page_size` (1–100, default 25). Empty filters mean all. Invalid parameters return 400; anonymous requests return JSON 401. Browser session authentication is used. Responses are marked private/non-cacheable. Summary counts cover the whole account, not only filtered rows.

Deleting an owned check-in requires the confirmation page and a CSRF-protected POST. Its reflection is deleted with it. Other users cannot view or delete the record.

## Production setup

A managed Python web service can use build command `bash build.sh` and start command from `Procfile`. Set private environment values on the host:

- `DJANGO_DEBUG=false`
- `DJANGO_SECRET_KEY`: a fresh private random secret
- `DJANGO_ALLOWED_HOSTS`: the exact application hostname
- `DJANGO_CSRF_TRUSTED_ORIGINS`: the exact HTTPS origin
- `DATABASE_URL`: managed PostgreSQL connection string
- `GEMINI_API_KEY`: private provider key
- `GEMINI_MODEL`: currently available provider model identifiers, comma-separated
- `PORT`: supplied by the web host

The start command migrates, optionally initializes demo accounts, and runs Gunicorn; WhiteNoise serves collected static files. On hosts with a shell, create a private account with `python manage.py createsuperuser`. On a free Render service without a shell, supply private `MOTIVA_DEMO_ACCOUNTS` JSON (up to three objects with `username` and a strong `password`) before the first startup. `python manage.py bootstrap_demo_accounts` creates normal accounts only, preserves existing accounts and passwords, and creates no synthetic AI results. Remove that environment variable after confirming account creation. Verify login, check-in, AI result, action editing, reflection, history/API, deletion, and persistence after restart. The proxy must set and sanitize `X-Forwarded-Proto` because Django trusts that header for HTTPS. Do not expose the backend directly through an untrusted proxy. Run `python manage.py check --deploy` with production environment settings.

Keep `.env`, databases and API keys out of Git. AI logs omit prompt text and raw provider errors. The app has no public signup or application-wide rate limiter; restrict access and configure provider quotas/host throttling for a public demo. Calls are synchronous and can span multiple per-model timeouts. Timer and account settings remain future extensions.

## Course submission

Team 17: Ashley Zhou and Lexxie Liu. Submit the final repository URL and an accessible actual-product video of at most three minutes through Canvas by December 8, 2026, at 11:59 PM. One submission covers the team. The existing A3 scope and verification materials remain in `docs/`.

## Final technical evidence

- [Live AI experiments and quality review](docs/ai_quality_review.md)
- [Verified deployment and limitations](docs/deployment_status.md)
- [Reproduce deployment](docs/deployment.md)
- [Public HTTP/security checks](docs/deployment_http_checks.json)
- [Hosted workflow checks](docs/deployed_workflow.json)
- [Controlled failure and improvement evidence](docs/failure_analysis.md)
- [Security](docs/security.md)
- [Hosting costs and 10,000-DAU scaling discussion](docs/infrastructure_cost_scalability.md)

The code and engineering verification are available here. The final product-demonstration video remains a separate team deliverable; it must show the actual application and be no longer than three minutes.
