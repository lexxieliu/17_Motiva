"""Create ordinary demo accounts from private environment configuration.

This is optional and idempotent. It never resets an existing account's password,
grants staff privileges, or manufactures AI results.
"""
import json
import os

from django.contrib.auth import get_user_model, password_validation
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction


class Command(BaseCommand):
    help = "Optionally initialize normal demo users from MOTIVA_DEMO_ACCOUNTS JSON."

    @transaction.atomic
    def handle(self, *args, **options):
        raw = os.environ.get("MOTIVA_DEMO_ACCOUNTS", "")
        if not raw:
            self.stdout.write("Demo account bootstrap is disabled.")
            return
        User = get_user_model()
        try:
            accounts = json.loads(raw)
            if not isinstance(accounts, list) or not 1 <= len(accounts) <= 3:
                raise ValueError
            names = set()
            for account in accounts:
                if not isinstance(account, dict):
                    raise ValueError
                username, password = account.get("username"), account.get("password")
                if not isinstance(username, str) or not username or username in names:
                    raise ValueError
                if not isinstance(password, str) or len(password) < 12:
                    raise ValueError
                names.add(username)
                candidate = User(username=username)
                User._meta.get_field("username").clean(username, candidate)
                password_validation.validate_password(password, candidate)
        except (ValueError, TypeError, ValidationError):
            raise CommandError("Invalid private demo account configuration; no accounts changed.") from None

        created = 0
        for account in accounts:
            if User.objects.filter(username=account["username"]).exists():
                continue
            User.objects.create_user(username=account["username"], password=account["password"])
            created += 1
        self.stdout.write(f"Created {created} normal demo account(s); existing accounts preserved.")
