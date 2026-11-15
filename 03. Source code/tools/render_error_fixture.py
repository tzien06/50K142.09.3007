"""Render the real logout error view for visual review without a debug route."""

import os
import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django

django.setup()
from django.db import DatabaseError
from django.test import Client
from accounts.models import User

client = Client()
client.force_login(User.objects.get(pk="0900000001"))
with patch("accounts.views.AuditLog.objects.create", side_effect=DatabaseError):
    response = client.post("/dang-xuat/", {"action": "confirm"})
assert response.status_code == 503
Path("artifacts").mkdir(exist_ok=True)
Path("artifacts/logout-error.html").write_bytes(response.content)
client.logout()
