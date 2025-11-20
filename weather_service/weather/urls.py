from django.urls import path
from .import views

app_name = "weather"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("dashboard/cities/", views.cities, name="cities"),
    path("dashboard/reports/", views.reports, name="reports"),
    path("dashboard/reports/download/", views.download_pdf_reports, name="download_report"),
    path("dashboard/profile/", views.profile, name="profile"),
]
