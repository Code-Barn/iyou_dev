from django.contrib import admin

from .models import FeedbackReport


@admin.register(FeedbackReport)
class FeedbackReportAdmin(admin.ModelAdmin):
    list_display = ("title", "app_slug", "severity", "status", "reporter_did", "created_at")
    list_filter = ("app_slug", "severity", "status")
    search_fields = ("title", "description", "reporter_did")
    readonly_fields = ("id", "created_at", "updated_at")
