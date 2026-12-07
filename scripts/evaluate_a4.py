"""Exercise five synthetic student workflows in a temporary database.

Default mode disables model calls. --live uses the configured Gemini key and
sends only these synthetic learning goals. Results are measured at runtime.
"""
import argparse
import json
import logging
import os
from pathlib import Path
import sys
import tempfile
import time
import re
from datetime import datetime, timezone

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--live", action="store_true")
parser.add_argument("--output", default="docs/evaluation_offline.json")
args = parser.parse_args()
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
os.environ["DJANGO_DEBUG"] = "true"
if not args.live:
    os.environ["GEMINI_API_KEY"] = ""

from django.conf import settings

with tempfile.TemporaryDirectory(prefix="motiva-evaluation-") as scratch:
    settings.DATABASES["default"] = {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": str(Path(scratch) / "evaluation.sqlite3"),
    }
    settings.ALLOWED_HOSTS = ["testserver"]
    import django
    django.setup()
    if args.live and not os.environ.get("GEMINI_API_KEY"):
        parser.error("Set GEMINI_API_KEY locally before running --live.")
    from django.contrib.auth import get_user_model
    from django.core.management import call_command
    from django.db import connections
    from django.test import Client
    from motiva.models import CheckIn, Reflection

    class ModelCapture(logging.Handler):
        def __init__(self):
            super().__init__()
            self.model = None

        def emit(self, record):
            match = re.search(r"AI suggestion ok: model=(\S+)", record.getMessage())
            if match:
                self.model = match.group(1)

    model_capture = ModelCapture()
    logging.getLogger("motiva.ai_suggestions").addHandler(model_capture)

    call_command("migrate", interactive=False, verbosity=0)
    owner = get_user_model().objects.create_user("evaluation-owner")
    other = get_user_model().objects.create_user("evaluation-other")
    client = Client(enforce_csrf_checks=True)
    client.force_login(owner)
    cases = [
        ("start", "Start a chemistry reaction-rates review", 15),
        ("confidence", "Attempt one calculus derivative problem", 10),
        ("value", "Connect statistics to my education research", 8),
        ("time", "Review one SQL join example before class", 5),
        ("other", "Outline the opening of a literature review", 12),
    ]
    rows = []
    for number, (barrier, goal, minutes) in enumerate(cases, 1):
        client.get("/checkins/new/")
        data = {"goal": goal, "barrier": barrier, "confidence": 2,
                "importance": 4, "demand": 3, "available_minutes": minutes,
                "csrfmiddlewaretoken": client.cookies["csrftoken"].value}
        started = time.perf_counter()
        model_capture.model = None
        response = client.post("/checkins/new/", data)
        latency_ms = round((time.perf_counter() - started) * 1000, 2)
        checkin = CheckIn.objects.filter(owner=owner, goal=goal).first()
        assert response.status_code == 302 and checkin is not None
        detail = response["Location"]
        assert client.get(detail).status_code == 200
        original_action = checkin.next_action
        edited = original_action + " Then record one note."
        csrf = client.cookies["csrftoken"].value
        saved = client.post(detail, {"next_action": edited, "csrfmiddlewaretoken": csrf})
        checkin.refresh_from_db()
        reflected = client.post(detail + "reflect/", {"outcome": "partial", "notes": "Synthetic workflow evaluation.", "csrfmiddlewaretoken": csrf})
        history = client.get("/history/")
        payload = client.get("/api/history/", {"q": goal}).json()
        source_expected = checkin.suggestion_source == ("ai" if args.live else "rule")
        points = [
            checkin.owner_id == owner.pk and bool(original_action.strip()),
            saved.status_code == 302 and checkin.next_action == edited,
            reflected.status_code == 302 and Reflection.objects.filter(checkin=checkin).exists() and goal.encode() in history.content,
            payload["count"] == 1 and payload["results"][0]["id"] == checkin.pk,
            source_expected,
        ]
        rows.append({
            "test": number, "input": {"goal": goal, "barrier": barrier, "minutes": minutes},
            "expected_behavior": "Save a scoped check-in, suggest an editable action, persist a reflection, and retrieve it through history/API.",
            "actual_output": original_action, "source": checkin.suggestion_source,
            "quality_1_to_10": 2 * sum(points), "request_latency_ms": latency_ms,
            "model_latency_ms": checkin.ai_latency_ms,
            "actual_model": model_capture.model,
            "strategy": checkin.ai_strategy,
            "estimated_minutes": checkin.ai_estimated_minutes,
            "rationale": checkin.ai_rationale,
        })
    client.force_login(other)
    assert client.get("/api/history/").json()["count"] == 0
    connections.close_all()

result = {"mode": "live" if args.live else "offline_fallback", "source_baseline": "c60c10c",
          "measured_at_utc": datetime.now(timezone.utc).isoformat(),
          "configured_models": os.environ.get("GEMINI_MODEL", "application defaults"),
          "quality_rubric": "2 points each for owned persisted action, editable action persistence, reflection/history persistence, scoped API retrieval, and expected suggestion source. This is a workflow score. Human semantic AI quality must be rated separately.",
          "cases": rows, "cross_account_isolation": "PASS"}
output = Path(args.output)
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(json.dumps(result, indent=2), encoding="utf-8")
lines = ["# Measured workflow evaluation", "", f"Mode `{result['mode']}`.", "", result["quality_rubric"], "",
         "| Test | Input | Expected Behavior | Actual Output | Quality (1–10) | Latency |",
         "| --- | --- | --- | --- | --- | --- |"]
for row in rows:
    safe = row["actual_output"].replace("|", "/").replace("\n", " ")
    lines.append(f"| {row['test']} | {row['input']['goal']} / {row['input']['barrier']} / {row['input']['minutes']} min | {row['expected_behavior']} | {safe} ({row['source']}) | {row['quality_1_to_10']} | {row['request_latency_ms']} ms |")
lines += ["", "Latency measures the check-in POST. Offline latency includes no provider request. Temporary test accounts and their database were removed after the run."]
output.with_suffix(".md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"Recorded {len(rows)} actual workflows in {output} and {output.with_suffix('.md')}")
