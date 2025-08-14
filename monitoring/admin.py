from django.contrib import admin

from .models import Vehicle, Telemetry


@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ("vehicle_id",)
    search_fields = ("vehicle_id",)


@admin.register(Telemetry)
class TelemetryAdmin(admin.ModelAdmin):
    list_display = (
        "vehicle",
        "created_at",
        "front_left_pressure",
        "front_right_pressure",
        "rear_left_pressure",
        "rear_right_pressure",
        "front_left_speed",
        "front_right_speed",
        "rear_left_speed",
        "rear_right_speed",
    )
    list_filter = ("vehicle", "created_at")


