from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from apps.core.auth import MyOIDCAuthenticationBackend
from apps.core.models import FeedbackReport


class DashboardViewTests(TestCase):
    def test_dashboard_renders_empty(self):
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "core/dashboard.html")
        self.assertContains(response, "Developer Portal HUD")

    def test_dashboard_shows_app_breakdown(self):
        FeedbackReport.objects.create(
            reporter_did="did:key:z6Mkalpha",
            app_slug="idp",
            title="Broken login loop",
            description="Session cookie not persisted.",
            severity="P0_BLOCKER",
        )
        FeedbackReport.objects.create(
            reporter_did="did:key:z6Mkbeta",
            app_slug="wun",
            title="Slow image load",
            description="CDN latency on profile photos.",
            severity="P2_COSMETIC",
        )
        response = self.client.get(reverse("dashboard"))
        self.assertContains(response, "Broken login loop")
        self.assertContains(response, "Slow image load")
        self.assertContains(response, "idp")


class ReportCreateViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="did:key:z6Mkcreator",
            password="test-password",
        )

    def test_anonymous_redirected_to_oidc(self):
        response = self.client.get(reverse("report_create"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("oidc", response.url)

    def test_authenticated_user_creates_report(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse("report_create"),
            {
                "app_slug": "hive",
                "title": "Feed not refreshing",
                "description": "New posts missing until hard reload.",
                "severity": "P1_HIGH",
                "diagnostic_payload": '{"screen": "feed", "net": "wifi"}',
            },
        )
        self.assertEqual(response.status_code, 302)
        report = FeedbackReport.objects.get()
        self.assertEqual(report.reporter_did, "did:key:z6Mkcreator")
        self.assertEqual(report.title, "Feed not refreshing")
        self.assertEqual(report.status, "OPEN")
        self.assertEqual(report.diagnostic_payload, {"screen": "feed", "net": "wifi"})

    def test_invalid_submission_shows_errors(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse("report_create"),
            {"app_slug": "play", "title": "", "description": "", "severity": "FEATURE"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response.context["form"], "title", "This field is required.")


class ReportDetailViewTests(TestCase):
    def test_detail_renders_payload(self):
        report = FeedbackReport.objects.create(
            reporter_did="did:key:z6Mkdetail",
            app_slug="ride",
            title="Map tiles flicker",
            description="Rendering glitch on zoom.",
            severity="P2_COSMETIC",
            diagnostic_payload={"browser": "safari", "version": "18"},
        )
        response = self.client.get(reverse("report_detail", kwargs={"pk": report.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "core/report_detail.html")
        self.assertContains(response, "Map tiles flicker")
        self.assertContains(response, "browser")


class OIDCUserMappingTests(TestCase):
    def test_sub_maps_to_username_and_unusable_password(self):
        backend = MyOIDCAuthenticationBackend()
        claims = {"sub": "did:key:z6MkogwZyYK8oWZyzrX4eSfUfweULePVjLtUZxPXW6uMeMJMd7wX"}
        user = backend.create_user(claims)
        self.assertEqual(user.username, claims["sub"])
        self.assertFalse(user.has_usable_password())

    def test_existing_sub_user_is_linked_not_duplicated(self):
        existing = User.objects.create(
            username="did:key:z6MkogwZyYK8oWZyzrX4eSfUfweULePVjLtUZxPXW6uMeMJMd7wX"
        )
        backend = MyOIDCAuthenticationBackend()
        matched = backend.filter_users_by_claims({"sub": existing.username})
        self.assertEqual(matched.count(), 1)
        self.assertEqual(matched.first(), existing)
