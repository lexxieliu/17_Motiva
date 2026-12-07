# Personal history API

`GET /api/history/` uses the current Django session. Anonymous access returns JSON with HTTP 401. Records and summary counts are restricted to the signed-in account. Responses include a no-store cache directive.

| Parameter | Meaning |
| --- | --- |
| `q` | Case-insensitive goal search, maximum 200 characters |
| `outcome` | `completed`, `partial`, `not_started`, or `pending` for a missing reflection |
| `source` | `ai` or `rule` |
| `page` | Page number starting at 1 |
| `page_size` | Records per page, 1–100, default 25 |

The response contains `count` for the filtered records, `page`, `page_size`, `has_next`, and `results`. Each record includes its goal, barrier, time, saved action, source, creation time, and reflection. `summary` contains all of the account's check-ins, reflected entries, completed outcomes, and AI-suggestion count. Summary values describe the account overall, including when a filter narrows the results. Invalid filters return HTTP 400.

Example after signing in on the same browser origin

```text
/api/history/?q=chemistry&outcome=partial&page_size=10
```

The History page uses the same filtering logic and provides a JSON link. It also offers confirmed deletion at `/checkins/<id>/delete/`. GET displays the confirmation. POST with a valid CSRF token deletes the owned check-in and its related reflection.
