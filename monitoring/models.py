from __future__ import annotations

from django.db import models


class Vehicle(models.Model):
    """Registered vehicle that provides telemetry."""

    vehicle_id = models.CharField(max_length=64, unique=True)

    def __str__(self) -> str:  # pragma: no cover
        return self.vehicle_id


class Telemetry(models.Model):
    """A snapshot of tire pressures and wheel speeds for a vehicle."""

    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name="telemetries")
    created_at = models.DateTimeField(auto_now_add=True)

    front_left_pressure = models.FloatField()
    front_right_pressure = models.FloatField()
    rear_left_pressure = models.FloatField()
    rear_right_pressure = models.FloatField()

    front_left_speed = models.FloatField()
    front_right_speed = models.FloatField()
    rear_left_speed = models.FloatField()
    rear_right_speed = models.FloatField()

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:  # pragma: no cover
        return f"Telemetry({self.vehicle.vehicle_id} @ {self.created_at:%Y-%m-%d %H:%M:%S})"


