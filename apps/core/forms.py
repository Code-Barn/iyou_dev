from django import forms

from .models import APP_CHOICES, SEVERITY_CHOICES, FeedbackReport


class FeedbackReportForm(forms.ModelForm):
    class Meta:
        model = FeedbackReport
        fields = ["app_slug", "title", "description", "severity", "diagnostic_payload"]
        widgets = {
            "app_slug": forms.Select(choices=APP_CHOICES),
            "severity": forms.Select(choices=SEVERITY_CHOICES),
            "description": forms.Textarea(attrs={"rows": 6}),
            "diagnostic_payload": forms.Textarea(
                attrs={"rows": 5, "placeholder": "Optional JSON telemetry payload"}
            ),
        }

    def clean_diagnostic_payload(self):
        value = self.cleaned_data.get("diagnostic_payload")
        return value or {}
