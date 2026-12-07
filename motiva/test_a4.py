import os
import json
from io import StringIO
from unittest import mock

from django.contrib.auth import get_user_model
from django.core.management import call_command, CommandError
from django.test import Client, TestCase
from django.urls import reverse

from .ai_suggestions import suggest_action, validate
from .models import CheckIn, Reflection
from .tests import CHECKIN_DATA


class PrivateDemoBootstrapTests(TestCase):
    def run_bootstrap(self, value):
        with mock.patch.dict(os.environ, {"MOTIVA_DEMO_ACCOUNTS": value}):
            call_command("bootstrap_demo_accounts", stdout=StringIO())

    def test_disabled_without_private_configuration(self):
        self.run_bootstrap("")
        self.assertEqual(get_user_model().objects.count(), 0)

    def test_creates_normal_accounts_without_admin_privileges(self):
        password = "Synthetic!Strong#Password37"
        self.run_bootstrap(json.dumps([{"username": "sample_student", "password": password}]))
        user = get_user_model().objects.get(username="sample_student")
        self.assertTrue(user.check_password(password))
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

    def test_rerun_preserves_existing_password(self):
        user = get_user_model().objects.create_user("sample_student", password="Existing!Password37")
        self.run_bootstrap(json.dumps([{"username": user.username, "password": "Replacement!Password38"}]))
        user.refresh_from_db()
        self.assertTrue(user.check_password("Existing!Password37"))

    def test_invalid_later_entry_creates_no_accounts(self):
        with self.assertRaises(CommandError):
            self.run_bootstrap(json.dumps([
                {"username": "valid_student", "password": "Synthetic!Strong#Password37"},
                {"username": "invalid_student", "password": "short"},
            ]))
        self.assertEqual(get_user_model().objects.count(), 0)


class HistoryAndDeletionTests(TestCase):
    def setUp(self):
        self.owner = get_user_model().objects.create_user("owner")
        self.other = get_user_model().objects.create_user("other")
        self.client.force_login(self.owner)
        self.checkin = CheckIn.objects.create(owner=self.owner, next_action="Read one example", **CHECKIN_DATA)
        self.other_checkin = CheckIn.objects.create(owner=self.other, next_action="Private action", **{**CHECKIN_DATA, "goal": "Other person's goal"})

    def test_api_requires_login(self):
        self.client.logout()
        response = self.client.get(reverse("history_api"))
        self.assertEqual(response.status_code, 401)
        self.assertIn("error", response.json())

    def test_api_and_summary_exclude_other_accounts(self):
        response = self.client.get(reverse("history_api"))
        data = response.json()
        self.assertEqual(data["count"], 1)
        self.assertEqual(data["summary"]["total"], 1)
        self.assertEqual(data["results"][0]["id"], self.checkin.pk)
        self.assertNotContains(response, "Other person's goal")
        self.assertIn("no-store", response.headers["Cache-Control"])

    def test_search_and_outcome_filter_match_saved_reflection(self):
        Reflection.objects.create(checkin=self.checkin, outcome="partial", notes="Made progress")
        data = self.client.get(reverse("history_api"), {"q": "CHEMISTRY", "outcome": "partial"}).json()
        self.assertEqual(data["count"], 1)
        self.assertEqual(data["results"][0]["notes"], "Made progress")
        self.assertEqual(self.client.get(reverse("history_api"), {"outcome": "pending"}).json()["count"], 0)

    def test_ai_source_filter(self):
        self.checkin.suggestion_source = "ai"
        self.checkin.save()
        self.assertEqual(self.client.get(reverse("history_api"), {"source": "rule"}).json()["count"], 0)
        self.assertEqual(self.client.get(reverse("history_api"), {"source": "ai"}).json()["count"], 1)

    def test_pagination_is_bounded(self):
        CheckIn.objects.create(owner=self.owner, next_action="Second step", **{**CHECKIN_DATA, "goal": "Second goal"})
        page = self.client.get(reverse("history_api"), {"page_size": 1}).json()
        self.assertEqual(len(page["results"]), 1)
        self.assertTrue(page["has_next"])
        second = self.client.get(reverse("history_api"), {"page_size": 1, "page": 2}).json()
        self.assertNotEqual(page["results"][0]["id"], second["results"][0]["id"])

    def test_api_rejects_invalid_filters(self):
        for query in ({"page_size": 101}, {"page": 0}, {"outcome": "unknown"}, {"q": "x" * 201}):
            with self.subTest(query=query):
                self.assertEqual(self.client.get(reverse("history_api"), query).status_code, 400)

    def test_html_rejects_invalid_filter_instead_of_showing_all_records(self):
        response = self.client.get(reverse("history_list"), {"outcome": "unknown"})
        self.assertEqual(response.status_code, 400)

    def test_delete_requires_confirmation_and_cascades(self):
        Reflection.objects.create(checkin=self.checkin, outcome="completed")
        url = reverse("checkin_delete", args=[self.checkin.pk])
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertTrue(CheckIn.objects.filter(pk=self.checkin.pk).exists())
        self.assertRedirects(self.client.post(url), reverse("history_list"))
        self.assertFalse(CheckIn.objects.filter(pk=self.checkin.pk).exists())
        self.assertFalse(Reflection.objects.filter(checkin_id=self.checkin.pk).exists())
        self.assertTrue(CheckIn.objects.filter(pk=self.other_checkin.pk).exists())

    def test_other_users_record_cannot_be_deleted(self):
        url = reverse("checkin_delete", args=[self.other_checkin.pk])
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.post(url).status_code, 404)

    def test_delete_post_enforces_csrf(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.owner)
        response = client.post(reverse("checkin_delete", args=[self.checkin.pk]))
        self.assertEqual(response.status_code, 403)
        self.assertTrue(CheckIn.objects.filter(pk=self.checkin.pk).exists())


class AIReliabilityTests(TestCase):
    def test_wrong_output_types_are_explicitly_rejected(self):
        for data in (
            {"strategy": "start", "action": 42, "rationale": "Small step", "estimated_minutes": 5},
            {"strategy": [], "action": "Read", "rationale": "Small step", "estimated_minutes": 5},
            {"strategy": "start", "action": "Read", "rationale": {}, "estimated_minutes": 5},
        ):
            with self.subTest(data=data), self.assertRaises(ValueError):
                validate(data, 10)

    @mock.patch.dict(os.environ, {"GEMINI_API_KEY": "synthetic-test-key"})
    @mock.patch("google.genai.Client", side_effect=RuntimeError("Synthetic initialization failure"))
    def test_client_initialization_failure_keeps_user_workflow_usable(self, client_factory):
        user = get_user_model().objects.create_user("client-failure")
        self.client.force_login(user)
        response = self.client.post(reverse("checkin_create"), CHECKIN_DATA, follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(CheckIn.objects.get().suggestion_source, "rule")
        self.assertContains(response, "Rule-based suggestion")

    @mock.patch.dict(os.environ, {"GEMINI_API_KEY": "synthetic-test-key", "GEMINI_MODEL": "test-model"})
    @mock.patch("motiva.ai_suggestions._generate", side_effect=RuntimeError("Private provider detail"))
    def test_provider_failure_log_excludes_raw_exception_message(self, generate):
        checkin = CheckIn(owner_id=1, **CHECKIN_DATA)
        with self.assertLogs("motiva.ai_suggestions", level="WARNING") as captured:
            self.assertIsNone(suggest_action(checkin))
        self.assertNotIn("Private provider detail", " ".join(captured.output))
