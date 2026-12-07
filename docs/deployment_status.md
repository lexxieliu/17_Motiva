# Verified deployed prototype

Public URL: https://motiva-team17-ashley.onrender.com

Verified December 7, 2026. Initial verified application code: `93dedbfcba96027280fcb7a717d0add3e8ec1871` (PR #2). The model-default pin and final evidence are subsequent changes on `main`; the host tracks that branch.

## Infrastructure and configuration

- Render free Python web service, Python 3.12.10, Oregon (US West).
- Render PostgreSQL 18, free 1 GB plan, same region. PostgreSQL backs both user records and sessions.
- Build: `bash build.sh`.
- Start: migrate, optional `bootstrap_demo_accounts`, then Gunicorn as specified in `Procfile`.
- WhiteNoise serves collected static files. DEBUG is false; exact allowed hostname, HTTPS origin and private Django secret are configured on the host.
- Model order: `gemini-3.5-flash-lite,gemini-3.1-flash-lite`; 20-second timeout per model, one SDK attempt per model. Gemini API key is a private environment variable.
- Three normal demo accounts were initialized with private random passwords. They have no staff privileges. The bootstrap secret was removed after creation; subsequent startup logs confirmed bootstrap disabled.
- No real credentials, database URLs, cookie values or handoff archives are committed.

## Observed workflow and reliability

| Check | Observed result |
| --- | --- |
| Public HTTPS login | Passed with private ordinary demo account. |
| Required input | Browser rejected an empty goal before submission. |
| Genuine hosted AI | A Gemini-generated power-rule action, strategy, estimated time and rationale were displayed. |
| Editing and persistence | Edited action saved, completed reflection saved, both visible in history and JSON. |
| Filters and pagination | Goal/outcome/source filtering returned the correct record; pagination and invalid page sizes checked. |
| Privacy | Anonymous API returned 401. A second account saw zero records and received 404 for another account's record and delete URL. |
| Deletion | An owned synthetic check-in and its reflection were deleted only after confirmation. The remaining AI record was retained. |
| Restart persistence | A check-in and reflection survived the model-configuration web redeploy; that fixture was subsequently deleted as part of deletion testing. |
| Static/security | CSS returned 200; HSTS, private no-store API responses, and Secure/HttpOnly session cookies observed. |

See `deployment_http_checks.json` and `deployed_workflow.json`. The local 27-test suite passes. Two five-case live-provider experiments, including failures, are in `evaluation_live_3_1.*`, `evaluation_live.*` and `ai_quality_review.md`. Reviews are AI-assisted rubric assessments, not independent human ratings or learning-outcome evidence.

## Actual limitations

The first two hosted Gemini 3.1 requests returned SDK ServerError. Both inputs were saved with correctly labeled rule fallbacks. Switching the primary to Gemini 3.5 produced a genuine hosted result, but a separate experiment still had one case where both providers failed. Provider availability is not guaranteed, and the fallback must never be presented as a real AI output.

Suggestions can assume subject details or underestimate time. Users must review and edit them. The API call is synchronous and may span two per-model timeouts. There is no public registration, application-wide rate limiter, or production load-test evidence.

## Cost and lifetime

Both selected Render compute plans are $0/month. Billing showed no card on file, current charges $0.00 and projected charges $0.00. Google AI Studio showed Free tier with paid billing not enabled. No paid plan or automatic upgrade was activated.

The provider displays **January 5, 2027** as the free database expiration date. Free web instances sleep after inactivity and may take roughly a minute to wake. Free quotas may limit AI calls or suspend hosting. These are course-demo resources, not a permanent production deployment.

Official references: https://render.com/docs/free and https://render.com/docs/ssh.
