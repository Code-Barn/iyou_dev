from django.urls import path

from .views import (
    DashboardView,
    ReportCreateView,
    ReportDetailView,
    ReportSubmitApiView,
)

urlpatterns = [
    path("", DashboardView.as_view(), name="dashboard"),
    path("report/new/", ReportCreateView.as_view(), name="report_create"),
    path("report/<uuid:pk>/", ReportDetailView.as_view(), name="report_detail"),
    path(
        "api/v1/reports/submit/",
        ReportSubmitApiView.as_view(),
        name="report_submit_api",
    ),
]
