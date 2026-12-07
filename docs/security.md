# Security and reliability

Secrets are loaded from environment variables or the local ignored `.env`. Public deployment requires `DJANGO_DEBUG=false`, a private random `DJANGO_SECRET_KEY`, exact `DJANGO_ALLOWED_HOSTS`, and the HTTPS origin in `DJANGO_CSRF_TRUSTED_ORIGINS`. Production enables HTTPS redirect, secure session/CSRF cookies, and HSTS. Only deploy behind a trusted reverse proxy that sets and sanitizes `X-Forwarded-Proto`.

Personal pages use authenticated requests and owner-scoped queries. The JSON API returns 401 for anonymous users and limits pagination to 100 records. Delete requests require POST, CSRF, and ownership. Deletion cascades to the associated reflection. HTML templates escape user text, and the model prompt truncates goals to 1,000 characters. Explicit output validation rejects incorrect field types, invalid strategies, empty or oversized text, and unsuitable minute values.

AI failures preserve the check-in through the rule-based fallback, including SDK initialization failures. Logs record model, timing, exception class, and token usage. Raw provider exception messages are excluded because they can contain request details. Prompt text and raw responses should remain outside application logs. Review host logs for elevated 5xx rates, increased fallback rates, and latency spikes.

Public registration is currently unavailable. Create course demonstration accounts through the private host console, with passwords entered interactively or supplied through a private environment variable. Do not publish a reusable real-user account or run `seed_demo` with a password in a public build log.

Application-wide rate limiting is a remaining deployment limitation. Before opening general public signup, add host-level request throttling and per-account quotas backed by a shared cache. Use Gemini project quotas and spending limits for the course deployment. A process-local counter would not reliably enforce limits across multiple web workers.

The form discloses external AI processing. Use synthetic, non-sensitive examples for evaluation and video. Provider data handling depends on the selected API tier. Keep the documented tier aligned with the account used for deployment.
