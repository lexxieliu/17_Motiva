# Motiva AI integration

Motiva sends a valid check-in to the Google Gemini API and returns one structured next action. The user reviews and edits the action before saving. The deployed model order is **gemini-3.5-flash-lite**, then **gemini-3.1-flash-lite**. The same explicit defaults are in `.env.example` and `motiva/ai_suggestions.py`. Override with a comma-separated GEMINI_MODEL value when provider availability changes.

## Why this approach

The task is short, structured study-action generation. A hosted Flash-Lite model requires no local GPU or weights and supports a schema for strategy, action, estimated_minutes and rationale. Format validation makes the result usable in a Django form; it does not establish educational usefulness or correctness. Source: https://ai.google.dev/gemini-api/docs/models.

## Input, output and Django workflow

The prompt contains a goal (up to 1,000 characters), readable barrier, available minutes, confidence/importance/demand ratings, and five curated strategies. No account ID, username, email or check-in ID is sent. Free-text goals can still contain private information, so the form warns users to avoid it.

A valid POST builds an unsaved check-in, calls `suggest_action`, validates the result and saves the suggestion plus source and latency. The detail page labels AI versus rule output. Original `suggested_action` is preserved separately from editable `next_action`; reflections and history use persisted records.

The JSON output must contain a known strategy, nonempty action and rationale (each at most 300 characters), and integer estimated_minutes between one and the available time. Wrong types, invalid JSON, client startup failure, provider errors and timeouts result in a clearly labeled rule fallback after the configured models are exhausted. A missing key immediately uses the fallback. Each model gets one SDK attempt. The deployed timeout is 20 seconds per model; two models can therefore span two timeout periods plus request overhead. Requests are synchronous.

## Reproduce evaluation

- Set a private GEMINI_API_KEY locally, then run `python scripts/evaluate_a4.py --live --output docs/evaluation_live.json`.
- Default offline mode (`python scripts/evaluate_a4.py`) disables provider calls and uses a temporary database. It does not establish real AI integration.
- `evaluation_live_3_1.json` preserves five genuine Gemini 3.1 workflows. `evaluation_live.json` preserves the later five-case deployment-model experiment, including one fallback after both provider attempts failed.
- `ai_quality_review.md` contains inputs, actual outputs, 1–10 rubric scores, measured latency and limitations for both experiments. These are AI-assisted rubric reviews, not independent human ratings. Script scores concern workflow correctness separately.
- `deployed_workflow.json` and `deployment_http_checks.json` record the public app workflow, actual AI result, privacy, persistence and security checks. Synthetic inputs only; no fabricated seed data were used.

Logs record model, latency, token counts and strategy. They omit prompts, raw responses and raw exception messages. CheckIn stores AI source, strategy, rationale, estimated time and latency. The original and edited action can be compared, but no user-study outcomes were measured.

## Limitations, privacy and cost

Observed provider ServerError caused two hosted fallbacks and one failed two-model evaluation case. Changing model order restored a genuine hosted response; availability remains uncertain. Suggestions can assume a particular mathematical procedure or propose too much work for the available time. Users must review them. Input instructions and schema checks reduce but do not eliminate prompt-injection risk. The application is study support, not counseling.

The actual account is Free tier with paid billing not enabled. Quotas can prevent calls; the app uses its fallback without enabling paid billing. Free-tier provider data practices differ from paid usage, so use synthetic inputs for course demonstrations. For a production deployment, review provider terms and privacy requirements. Keys remain in local .env/host environment variables and are excluded from Git. No application-wide rate limiter or production throughput benchmark is claimed.
