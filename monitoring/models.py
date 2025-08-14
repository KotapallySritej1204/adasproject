"""
@file models.py
@brief Database models for vehicle telemetry and monitoring system.

@details This module defines Django models for storing vehicle information and
telemetry data. It provides the data layer for the tire monitoring system,
allowing persistence of vehicle readings and historical data analysis.

@author ADAS Project Team
@date 2024
@version 1.0
@copyright MIT License

@see adasproject/tire_monitoring_system.py
@see monitoring/views.py
@see monitoring/admin.py
"""

from __future__ import annotations

from django.db import models


class Vehicle(models.Model):
    """
    @brief Registered vehicle that provides telemetry data.
    
    @details Represents a vehicle in the monitoring system. Each vehicle has a
    unique identifier and can have multiple telemetry records associated with it.
    This model serves as the parent for telemetry data and provides vehicle
    identification for the monitoring system.
    
    @note vehicle_id must be unique across all vehicles
    @note Related telemetry records are accessed via the 'telemetries' reverse relationship
    
    @author ADAS Project Team
    @version 1.0
    
    @see Telemetry
    """

    vehicle_id = models.CharField(
        max_length=64, 
        unique=True,
        help_text="Unique identifier for the vehicle (e.g., 'VEH001', 'DEMO-VEH-001')"
    )

    def __str__(self) -> str:
        """
        @brief String representation of the vehicle.
        
        @return Vehicle identifier string
        @retval str The vehicle_id of this vehicle
        
        @note Used for Django admin interface and debugging
        """
        return self.vehicle_id

    class Meta:
        """
        @brief Meta options for the Vehicle model.
        
        @details Provides metadata and configuration options for the Vehicle model.
        """
        verbose_name = "Vehicle"
        verbose_name_plural = "Vehicles"
        ordering = ["vehicle_id"]


class Telemetry(models.Model):
    """
    @brief A snapshot of tire pressures and wheel speeds for a vehicle.
    
    @details Represents a single telemetry reading from a vehicle, including
    all four tire pressures and four wheel speeds. This model stores historical
    data for analysis and provides the basis for real-time monitoring and
    alert generation.
    
    @note Each telemetry record is linked to a specific vehicle
    @note Timestamps are automatically created when records are saved
    @note Records are ordered by creation time (newest first)
    
    @author ADAS Project Team
    @version 1.0
    
    @see Vehicle
    @see adasproject.tire_monitoring_system.TirePressureStabilityMonitor
    """

    vehicle = models.ForeignKey(
        Vehicle, 
        on_delete=models.CASCADE, 
        related_name="telemetries",
        help_text="The vehicle this telemetry reading belongs to"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Timestamp when this telemetry reading was created"
    )

    # Tire pressure fields (in PSI)
    front_left_pressure = models.FloatField(
        help_text="Front left tire pressure in PSI"
    )
    front_right_pressure = models.FloatField(
        help_text="Front right tire pressure in PSI"
    )
    rear_left_pressure = models.FloatField(
        help_text="Rear left tire pressure in PSI"
    )
    rear_right_pressure = models.FloatField(
        help_text="Rear right tire pressure in PSI"
    )

    # Wheel speed fields (in km/h)
    front_left_speed = models.FloatField(
        help_text="Front left wheel speed in km/h"
    )
    front_right_speed = models.FloatField(
        help_text="Front right wheel speed in km/h"
    )
    rear_left_speed = models.FloatField(
        help_text="Rear left wheel speed in km/h"
    )
    rear_right_speed = models.FloatField(
        help_text="Rear right wheel speed in km/h"
    )

    class Meta:
        """
        @brief Meta options for the Telemetry model.
        
        @details Configures ordering and metadata for telemetry records.
        Records are ordered by creation time with newest first for easy
        access to the most recent readings.
        """
        ordering = ["-created_at"]
        verbose_name = "Telemetry"
        verbose_name_plural = "Telemetry Records"

    def __str__(self) -> str:
        """
        @brief String representation of the telemetry record.
        
        @return Formatted string with vehicle ID and timestamp
        @retval str Format: "Telemetry(VEH001 @ 2024-01-15 14:30:25)"
        
        @note Used for Django admin interface and debugging
        """
        return f"Telemetry({self.vehicle.vehicle_id} @ {self.created_at:%Y-%m-%d %H:%M:%S})"

    def get_pressures_dict(self) -> dict:
        """
        @brief Get tire pressures as a dictionary.
        
        @details Returns all tire pressures in a format compatible with the
        TirePressureStabilityMonitor class.
        
        @return Dictionary mapping wheel names to pressure values
        @retval dict Keys: "front_left", "front_right", "rear_left", "rear_right"
        @retval Values: Pressure in PSI (float)
        
        @note Useful for creating monitor instances from database records
        
        @see adasproject.tire_monitoring_system.TirePressureStabilityMonitor
        """
        return {
            "front_left": self.front_left_pressure,
            "front_right": self.front_right_pressure,
            "rear_left": self.rear_left_pressure,
            "rear_right": self.rear_right_pressure,
        }

    def get_speeds_dict(self) -> dict:
        """
        @brief Get wheel speeds as a dictionary.
        
        @details Returns all wheel speeds in a format compatible with the
        TirePressureStabilityMonitor class.
        
        @return Dictionary mapping wheel names to speed values
        @retval dict Keys: "front_left", "front_right", "rear_left", "rear_right"
        @retval Values: Speed in km/h (float)
        
        @note Useful for creating monitor instances from database records
        
        @see adasproject.tire_monitoring_system.TirePressureStabilityMonitor
        """
        return {
            "front_left": self.front_left_speed,
            "front_right": self.front_right_speed,
            "rear_left": self.rear_left_speed,
            "rear_right": self.rear_right_speed,
        }


