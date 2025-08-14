from django.urls import path

from .views import status_view, api_ingest, api_latest, vehicles_overview

urlpatterns = [
    path("", status_view, name="status"),
    path("vehicles/", vehicles_overview, name="vehicles_overview"),
    path("api/telemetry/ingest", api_ingest, name="api_ingest"),
    path("api/telemetry/latest", api_latest, name="api_latest"),
]


