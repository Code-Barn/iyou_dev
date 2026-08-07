import json

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count
from django.http import JsonResponse
from django.urls import reverse
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.views.generic import DetailView, FormView, TemplateView

from .forms import FeedbackReportForm
from .models import APP_CHOICES, SEVERITY_CHOICES, STATUS_CHOICES, FeedbackReport


class DashboardView(TemplateView):
    template_name = "core/dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["recent_reports"] = FeedbackReport.objects.all()[:10]
        context["app_breakdown"] = (
            FeedbackReport.objects.values("app_slug").annotate(count=Count("id")).order_by("-count")
        )
        context["severity_choices"] = SEVERITY_CHOICES
        context["status_choices"] = STATUS_CHOICES
        context["app_choices"] = APP_CHOICES
        context["total_reports"] = FeedbackReport.objects.count()
        return context


class ReportCreateView(LoginRequiredMixin, FormView):
    template_name = "core/report_form.html"
    form_class = FeedbackReportForm

    def form_valid(self, form):
        report = form.save(commit=False)
        report.reporter_did = self.request.user.username
        report.save()
        self.report = report
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("report_detail", kwargs={"pk": self.report.pk})


class ReportDetailView(DetailView):
    model = FeedbackReport
    template_name = "core/report_detail.html"
    context_object_name = "report"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["diagnostic_pretty"] = json.dumps(
            self.object.diagnostic_payload,
            indent=2,
            sort_keys=True,
        )
        return context


@method_decorator(csrf_exempt, name="dispatch")
class ReportSubmitApiView(View):
    def post(self, request):
        try:
            payload = json.loads(request.body or b"{}")
        except json.JSONDecodeError:
            return JsonResponse({"error": "Request body must be valid JSON."}, status=400)

        required = {"app_slug", "title", "description", "severity"}
        missing = required - payload.keys()
        if missing:
            return JsonResponse(
                {"error": f"Missing required fields: {', '.join(sorted(missing))}."},
                status=400,
            )

        if request.user.is_authenticated:
            payload["reporter_did"] = request.user.username

        if "reporter_did" not in payload:
            return JsonResponse(
                {"error": "Missing required field: reporter_did."},
                status=400,
            )

        data = {
            "reporter_did": payload["reporter_did"],
            "app_slug": payload["app_slug"],
            "title": payload["title"],
            "description": payload["description"],
            "severity": payload["severity"],
            "diagnostic_payload": payload.get("diagnostic_payload") or {},
        }

        form = FeedbackReportForm(data)
        if not form.is_valid():
            return JsonResponse({"error": "Validation failed.", "fields": form.errors}, status=400)

        report = form.save(commit=False)
        report.reporter_did = data["reporter_did"]
        report.save()
        return JsonResponse(
            {
                "id": str(report.id),
                "app_slug": report.app_slug,
                "title": report.title,
                "severity": report.severity,
                "status": report.status,
                "reporter_did": report.reporter_did,
                "created_at": report.created_at.isoformat(),
                "url": request.build_absolute_uri(
                    reverse("report_detail", kwargs={"pk": report.id})
                ),
            },
            status=201,
        )
