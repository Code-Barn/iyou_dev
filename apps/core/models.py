import uuid

from django.db import models

APP_CHOICES = [
    ("idp", "IDP"),
    ("wun", "Wun"),
    ("poly", "Poly"),
    ("name", "Name"),
    ("hive", "Hive"),
    ("ride", "Ride"),
    ("dctech", "DCTech"),
    ("safe", "Safe"),
    ("talk", "Talk"),
    ("clar", "Clar"),
    ("play", "Play"),
]

SEVERITY_CHOICES = [
    ("P0_BLOCKER", "P0 - Blocker"),
    ("P1_HIGH", "P1 - High"),
    ("P2_COSMETIC", "P2 - Cosmetic"),
    ("FEATURE", "Feature Request"),
]

STATUS_CHOICES = [
    ("OPEN", "Open"),
    ("TRIAGED", "Triaged"),
    ("IN_PROGRESS", "In Progress"),
    ("RESOLVED", "Resolved"),
    ("CLOSED", "Closed"),
]


class FeedbackReport(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    reporter_did = models.CharField(max_length=255, db_index=True)
    app_slug = models.CharField(max_length=32, choices=APP_CHOICES)
    title = models.CharField(max_length=255)
    description = models.TextField()
    severity = models.CharField(max_length=32, choices=SEVERITY_CHOICES)
    status = models.CharField(max_length=32, default="OPEN", choices=STATUS_CHOICES)
    diagnostic_payload = models.JSONField(default=dict, blank=True)
    github_issue_url = models.URLField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Feedback Report"
        verbose_name_plural = "Feedback Reports"

    def __str__(self) -> str:
        return f"[{self.app_slug}] {self.title}"
