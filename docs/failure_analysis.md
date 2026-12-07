# Failure analysis and measured improvements

The baseline was GitHub commit `ee2f327`. Deterministic fault probes reproduced the first two failures before editing the code. These probes injected synthetic data or an SDK startup exception. They did not simulate a successful paid or free-tier model call.

| Case | Before | Cause and impact | Modification | After |
| --- | --- | --- | --- | --- |
| SDK client cannot initialize | `suggest_action` propagated RuntimeError | Client creation was outside the protected model-call block. A startup/configuration exception interrupted the check-in request instead of preserving the user's workflow. | Catch client initialization failures, record only the exception class, and return the existing fallback signal. | Probe returns `None`. An HTTP regression test confirms the check-in persists and the action page displays a rule-based suggestion. |
| Model returns a number for the action | Validator raised AttributeError on `.strip()` | Output types were assumed. The outer model handler could fall back, but the validator did not produce its documented validation failure and malformed values were difficult to diagnose consistently. | Check that strategy/action/rationale are strings before string processing. | The same numeric action raises ValueError. Tests also reject a list strategy and an object rationale. |
| Personal history export unavailable | `/api/history/` returned 404 | Users could review history only in HTML. The app had no structured history interface for reporting or later analysis. | Add a login-protected, owner-filtered JSON API with validated filters and bounded pagination. | Anonymous requests receive a JSON 401. Authenticated tests retrieve only the owner's records and reject invalid query values with 400. |

## Remaining limitations

- Rule-based suggestions remain generic. The five recorded offline outputs repeat strategy-level advice without incorporating the goal's subject. Live AI quality must be assessed separately with the prepared five cases.
- Model processing remains synchronous. Each configured model has one SDK attempt and a configurable 1–30 second timeout. Two default models can still produce roughly two timeout intervals plus overhead. A background job and a single overall deadline would improve user wait time at scale.
- The production settings and server configuration pass local checks. A hosted URL, live model response quality, and load capacity still require the deployment and live evaluation assigned to Lexxie.

## Observed provider availability during deployment

On December 7, the hosted Gemini 3.1 call returned SDK ServerError on two separate check-ins. The app saved both records and labeled the fallback correctly. No provider HTTP code was included in the sanitized application logs. A separate five-case two-model run produced four real Gemini 3.5 results and one fallback after both attempts failed; these results are retained in evaluation_live.json.

The hosted model order was changed to gemini-3.5-flash-lite,gemini-3.1-flash-lite. A subsequent hosted request produced a real Gemini 3.5 suggestion, which was edited, reflected on and retrieved from PostgreSQL-backed history. This is an observed recovery and a continued availability limitation, not proof that provider failures are eliminated. Both models remain on the configured free-tier account; no paid billing was enabled.
