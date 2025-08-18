from django.urls import path

from .views import status_view, vehicles_overview

urlpatterns = [
    path("", status_view, name="status"),
    path("vehicles/", vehicles_overview, name="vehicles_overview"),
]


