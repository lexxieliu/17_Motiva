# Infrastructure cost and scalability

Planning estimates were prepared December 6, 2026. They are estimates under explicit assumptions. Confirm rates and the chosen model before activating paid services.

## Two feasible deployment approaches

Both approaches use hosted Gemini inference, a CPU web service, and PostgreSQL. No local GPU or model-weight storage is required. A small course pilot can start with one web instance and one database, then measure memory, concurrency, and response time.

| Factor | Render web service and managed PostgreSQL | Railway web service and PostgreSQL |
| --- | --- | --- |
| Resource starting point | Published entry paid sizes are 512 MB RAM / 0.5 CPU for the web tier and 256 MB for PostgreSQL. Treat these as a starting configuration to test. | For illustration, assume a combined 1 GB average RAM, 0.1 average active vCPU, and 1 GB database volume. |
| Monthly compute estimate | Published starting prices are $7 web plus $6 database, about $13 before storage, egress, and inference charges. | Hobby has a $5 minimum usage commitment. At published per-second rates, the assumed resources cost about $12.16 over 30 days, before egress and inference. The $5 commitment is included in usage rather than added again. |
| Latency | Network and model response time are likely to dominate. No comparative host benchmark was run. | Same inference dependency. No measured evidence supports ranking the hosts by latency. |
| Maintenance | Managed web runtime and database. Configure backups, secrets, and monitoring. | Managed deployment and database service. Monitor variable resource consumption. |
| Scaling | Add capacity and workers, then introduce a task queue. | Increase resources/replicas, then introduce a task queue. |
| Privacy | User goals reach Gemini under the selected API tier. Protect database access and environment secrets. | The same provider-processing considerations apply. |

Railway arithmetic uses 30 days = 2,592,000 seconds. RAM costs $0.00000386 per GB-second, CPU $0.00000772 per vCPU-second, and volume $0.00000006 per GB-second. The illustrative total is $10.00512 + $2.001024 + $0.15552 = $12.161664. This does not measure the app's actual resource use.

## Inference estimate

For a stable pricing example, Gemini 3.1 Flash-Lite standard text pricing lists $0.25 per million input tokens and $1.50 per million output tokens, including thinking. This calculation uses that pinned model. The `latest` alias can resolve to a different model and price.

Assume 600 billed input tokens and 150 total billed output tokens per successful check-in. One call costs `(600 × 0.25 + 150 × 1.50) / 1,000,000 = $0.000375`. At 1,000 check-ins/month, that is about $0.375 in inference. Actual token counts, failed requests, and model retries change the estimate. The free tier has quotas and distinct data-use terms, so its capacity should not be assumed to support a public production app.

## Growth to 10000 daily active users

Assume two check-ins per daily user, 20,000 check-ins/day, a 30-day month, a 20-fold peak-to-average arrival rate, and ten seconds of provider latency. These are planning assumptions, not load-test measurements.

- Average AI arrival rate is `20,000 / 86,400 = 0.23 requests/second`. The assumed peak is about 4.6 requests/second. At ten seconds per model call, roughly 46 calls may be in flight. The proposed two workers with two threads each cannot serve that peak synchronously. Model quotas and blocked web-worker capacity become the first bottlenecks.
- Move inference into queued background jobs. Return a saved task identifier and show a pending state, then poll for the result. Use a shared queue/cache, bounded concurrency, per-user quotas, and a single overall timeout budget. Retain fallback behavior.
- Use a managed PostgreSQL database, index owner/time and measured high-use filters, paginate HTML and API history, and add connection pooling when scaling web workers. Keep secrets and the queue shared across replicas. Measure p95 latency, error/fallback rates, database connections, and memory before sizing instances.
- The illustrative model-token budget is about `$7.50/day`, or `$225/month`. If a call uses the configured maximum 2,048 output tokens, the same input assumption gives about `$64.44/day`, or `$1,933.20/month`, for one model attempt per check-in. Additional attempts can increase usage further. Track actual billed tokens and set provider spending controls.
- At an assumed 2 KB of combined check-in/reflection payload per check-in, raw data grows by roughly 1.2 GB per 30 days. Indexes, row overhead, backups, and longer text increase storage needs. Select retention and backup policies before sizing the database.

Infrastructure for this scale should therefore be chosen from measured load tests. The small course hosting configuration is a pilot configuration.

## Sources

- [Render Django hosting and published starting prices](https://render.com/hosting/django)
- [Railway pricing](https://railway.com/pricing)
- [Gemini API pricing](https://ai.google.dev/gemini-api/docs/pricing)

## Actual course-demo plan

The deployed demo uses a free Render Python web service and free 1 GB Render PostgreSQL in Oregon. Both compute plans were explicitly selected at $0/month. The workspace billing page showed no card on file, current charges $0.00 and projected charges $0.00; Google AI Studio showed Free tier with Set up billing still available. No paid billing was enabled. The paid-plan figures above are comparisons, not subscriptions purchased for this project.

The provider displays January 5, 2027 as the free database expiration date. Free web instances sleep when idle and can take roughly a minute to wake. Exceeding free quotas can prevent AI calls or suspend hosting; the application must use its labeled fallback, and the team must not silently enable billing.
