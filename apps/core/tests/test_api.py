import json

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from apps.core.models import FeedbackReport

API_URL = reverse("report_submit_api")


class ReportSubmitApiTests(TestCase):
    def test_valid_submission_creates_report(self):
        response = self.client.post(
            API_URL,
            data=json.dumps(
                {
                    "reporter_did": "did:key:z6Mkapi",
                    "app_slug": "talk",
                    "title": "Voice lag on calls",
                    "description": "Audio drifts after 30s.",
                    "severity": "P1_HIGH",
                    "diagnostic_payload": {"codec": "opus", "latency_ms": 800},
                }
            ),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 201)
        body = response.json()
        self.assertEqual(body["app_slug"], "talk")
        self.assertEqual(body["reporter_did"], "did:key:z6Mkapi")
        self.assertEqual(body["status"], "OPEN")

        report = FeedbackReport.objects.get(id=body["id"])
        self.assertEqual(report.title, "Voice lag on calls")
        self.assertEqual(report.diagnostic_payload, {"codec": "opus", "latency_ms": 800})

    def test_authenticated_submission_uses_session_did(self):
        user = User.objects.create_user(username="did:key:z6Mksession")
        self.client.force_login(user)
        response = self.client.post(
            API_URL,
            data=json.dumps(
                {
                    "app_slug": "safe",
                    "title": "2FA prompt missing",
                    "description": "No challenge on new device.",
                    "severity": "P0_BLOCKER",
                }
            ),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["reporter_did"], "did:key:z6Mksession")

    def test_missing_required_fields_returns_400(self):
        response = self.client.post(
            API_URL,
            data=json.dumps({"title": "No app slug"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.json())

    def test_invalid_json_returns_400(self):
        response = self.client.post(API_URL, data="{not json", content_type="application/json")
        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.json())

    def test_unauthenticated_without_reporter_did_returns_400(self):
        response = self.client.post(
            API_URL,
            data=json.dumps(
                {
                    "app_slug": "play",
                    "title": "Crash on boot",
                    "description": "App exits immediately.",
                    "severity": "P0_BLOCKER",
                }
            ),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("reporter_did", response.json()["error"])
