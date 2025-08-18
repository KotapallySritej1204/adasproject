"""
@file tire_monitoring_system.py
@brief Core tire pressure and stability monitoring logic for vehicle safety systems.

@details This module provides a comprehensive monitoring system for vehicle tire pressure
and wheel stability, including ESP (Electronic Stability Program) alerts and
tire pressure monitoring. It implements the TirePressureStabilityMonitor class
which tracks four tire pressures and four wheel speeds, detecting abnormal
conditions and providing real-time alerts.

@author ADAS Project Team
@date 2024
@version 1.0
@copyright MIT License

@see monitoring/views.py
@see monitoring/models.py
"""

from typing import Dict


class TirePressureStabilityMonitor:
    """
    @brief A comprehensive monitoring system for vehicle tire pressure and wheel stability.
    
    @details This class monitors tire pressures across all four wheels, tracks wheel speeds,
    and provides alerts for potential safety issues including tire pressure anomalies
    and wheel slip conditions. It implements industry-standard thresholds for
    pressure monitoring and ESP-like slip detection.
    
    @note All pressure values are in PSI (Pounds per Square Inch)
    @note All speed values are in km/h (Kilometers per Hour)
    
    @example
    @code
    monitor = TirePressureStabilityMonitor("VEH001")
    monitor.update_tire_pressure("front_left", 32.5)
    monitor.update_wheel_speed("front_right", 65.0)
    alerts = monitor.check_esp_alert()
    @endcode
    
    @author ADAS Project Team
    @version 1.0
    """
    
    # Constants for pressure ranges and thresholds
    MIN_TIRE_PRESSURE = 20.0  #!< Minimum safe tire pressure in PSI
    MAX_TIRE_PRESSURE = 50.0  #!< Maximum safe tire pressure in PSI
    NORMAL_PRESSURE_MIN = 28.0  #!< Normal pressure range minimum in PSI
    NORMAL_PRESSURE_MAX = 35.0  #!< Normal pressure range maximum in PSI
    WHEEL_SPEED_MISMATCH_THRESHOLD = 5.0  #!< Speed difference threshold for slip detection in km/h
    MAX_WHEEL_SPEED = 200.0  #!< Maximum realistic wheel speed in km/h
    
    def __init__(
        self,
        vehicle_id: str,
        front_left_pressure: float = 32.0,
        front_right_pressure: float = 32.0,
        rear_left_pressure: float = 32.0,
        rear_right_pressure: float = 32.0,
    ) -> None:
        """
        @brief Initialize the tire pressure and stability monitoring system.
        
        @details Creates a new monitor instance with default values for all tire pressures
        and wheel speeds. Validates initial pressure values and raises exceptions
        for invalid inputs.
        
        @param[in] vehicle_id Unique identifier for the vehicle (e.g., "VEH001")
        @param[in] front_left_pressure Front left tire pressure in PSI (default: 32.0)
        @param[in] front_right_pressure Front right tire pressure in PSI (default: 32.0)
        @param[in] rear_left_pressure Rear left tire pressure in PSI (default: 32.0)
        @param[in] rear_right_pressure Rear right tire pressure in PSI (default: 32.0)
        
        @exception ValueError If any tire pressure is negative or exceeds maximum safe pressure
        
        @note Default pressure of 32.0 PSI is typical for passenger vehicles
        @note All wheel speeds are initialized to 0.0 km/h
        
        @see _validate_pressure()
        """
        self.vehicle_id = vehicle_id

        # Validate and set tire pressures
        self._validate_pressure(front_left_pressure)
        self._validate_pressure(front_right_pressure)
        self._validate_pressure(rear_left_pressure)
        self._validate_pressure(rear_right_pressure)

        self.front_left_pressure = front_left_pressure
        self.front_right_pressure = front_right_pressure
        self.rear_left_pressure = rear_left_pressure
        self.rear_right_pressure = rear_right_pressure

        # Initialize wheel speeds
        self.wheel_speeds: Dict[str, float] = {
            "front_left": 0.0,
            "front_right": 0.0,
            "rear_left": 0.0,
            "rear_right": 0.0,
        }

    def _validate_pressure(self, pressure: float) -> None:
        """
        @brief Validate tire pressure values.
        
        @details Checks if the provided pressure is within acceptable bounds.
        Raises ValueError for negative pressures or pressures exceeding the
        maximum safe threshold.
        
        @param[in] pressure Tire pressure to validate in PSI
        
        @exception ValueError If pressure is negative or exceeds maximum safe pressure
        
        @note Uses class constants MIN_TIRE_PRESSURE and MAX_TIRE_PRESSURE
        @note This is a private method intended for internal use only
        
        @see update_tire_pressure()
        """
        if pressure < 0:
            raise ValueError("Tire pressure cannot be negative")
        if pressure > self.MAX_TIRE_PRESSURE:
            raise ValueError(
                f"Tire pressure {pressure} PSI exceeds maximum safe pressure {self.MAX_TIRE_PRESSURE} PSI"
            )

    def _validate_speed(self, speed: float) -> None:
        """
        @brief Validate wheel speed values.
        
        @details Checks if the provided speed is within acceptable bounds.
        Raises ValueError for negative speeds or speeds exceeding the
        maximum realistic threshold.
        
        @param[in] speed Wheel speed to validate in km/h
        
        @exception ValueError If speed is negative or exceeds maximum realistic speed
        
        @note Uses class constant MAX_WHEEL_SPEED
        @note This is a private method intended for internal use only
        
        @see update_wheel_speed()
        """
        if speed < 0:
            raise ValueError("Wheel speed cannot be negative")
        if speed > self.MAX_WHEEL_SPEED:
            raise ValueError(
                f"Wheel speed {speed} km/h exceeds maximum realistic speed {self.MAX_WHEEL_SPEED} km/h"
            )

    def update_tire_pressure(self, wheel: str, new_pressure: float) -> None:
        """
        @brief Update tire pressure for a specific wheel.
        
        @details Validates the wheel identifier and new pressure value, then
        updates the corresponding tire pressure. This method is used for
        real-time pressure monitoring and updates.
        
        @param[in] wheel Wheel identifier ('front_left', 'front_right', 'rear_left', 'rear_right')
        @param[in] new_pressure New tire pressure in PSI
        
        @exception ValueError If wheel identifier is invalid or pressure is invalid
        
        @note Valid wheel identifiers: "front_left", "front_right", "rear_left", "rear_right"
        @note Pressure validation includes negative check and maximum threshold check
        
        @see _validate_pressure()
        @see check_tire_pressure_alert()
        """
        valid_wheels = ["front_left", "front_right", "rear_left", "rear_right"]
        if wheel not in valid_wheels:
            raise ValueError(f"Invalid wheel identifier. Must be one of: {valid_wheels}")

        self._validate_pressure(new_pressure)

        if wheel == "front_left":
            self.front_left_pressure = new_pressure
        elif wheel == "front_right":
            self.front_right_pressure = new_pressure
        elif wheel == "rear_left":
            self.rear_left_pressure = new_pressure
        elif wheel == "rear_right":
            self.rear_right_pressure = new_pressure

    def update_wheel_speed(self, wheel: str, new_speed: float) -> None:
        """
        @brief Update wheel speed for a specific wheel.
        
        @details Validates the wheel identifier and new speed value, then
        updates the corresponding wheel speed. This method is used for
        real-time speed monitoring and ESP calculations.
        
        @param[in] wheel Wheel identifier ('front_left', 'front_right', 'rear_left', 'rear_right')
        @param[in] new_speed New wheel speed in km/h
        
        @exception ValueError If wheel identifier is invalid or speed is invalid
        
        @note Valid wheel identifiers: "front_left", "front_right", "rear_left", "rear_right"
        @note Speed validation includes negative check and maximum threshold check
        
        @see _validate_speed()
        @see check_esp_alert()
        """
        valid_wheels = ["front_left", "front_right", "rear_left", "rear_right"]
        if wheel not in valid_wheels:
            raise ValueError(f"Invalid wheel identifier. Must be one of: {valid_wheels}")

        self._validate_speed(new_speed)
        self.wheel_speeds[wheel] = new_speed

    def check_esp_alert(self) -> Dict[str, bool]:
        """
        @brief Detect wheel speed mismatches that could indicate slip conditions.
        
        @details Compares wheel speeds across different axes to detect potential
        slip conditions. This implements ESP-like functionality by monitoring
        speed differences between wheels on the same axle and side.
        
        @return Dictionary with wheel pairs and their slip status
        @retval Dict[str, bool] Keys: "front_axle", "rear_axle", "left_side", "right_side"
        @retval True if slip detected, False if normal
        
        @note Uses WHEEL_SPEED_MISMATCH_THRESHOLD constant for slip detection
        @note Checks front axle, rear axle, left side, and right side independently
        @note Returns True for any speed difference exceeding the threshold
        
        @see WHEEL_SPEED_MISMATCH_THRESHOLD
        @see update_wheel_speed()
        """
        alerts: Dict[str, bool] = {}

        # Check front axle
        front_diff = abs(self.wheel_speeds["front_left"] - self.wheel_speeds["front_right"])
        alerts["front_axle"] = front_diff > self.WHEEL_SPEED_MISMATCH_THRESHOLD

        # Check rear axle
        rear_diff = abs(self.wheel_speeds["rear_left"] - self.wheel_speeds["rear_right"])
        alerts["rear_axle"] = rear_diff > self.WHEEL_SPEED_MISMATCH_THRESHOLD

        # Check left side
        left_diff = abs(self.wheel_speeds["front_left"] - self.wheel_speeds["rear_left"])
        alerts["left_side"] = left_diff > self.WHEEL_SPEED_MISMATCH_THRESHOLD

        # Check right side
        right_diff = abs(self.wheel_speeds["front_right"] - self.wheel_speeds["rear_right"])
        alerts["right_side"] = right_diff > self.WHEEL_SPEED_MISMATCH_THRESHOLD

        return alerts

    def check_tire_pressure_alert(self) -> Dict[str, Dict[str, bool]]:
        """
        @brief Check for over/under pressure conditions for all tires.
        
        @details Analyzes all four tire pressures against multiple thresholds to
        determine pressure alert conditions. Provides detailed status for
        each wheel including under-pressure, over-pressure, low-pressure,
        and high-pressure conditions.
        
        @return Dictionary with wheel names and their pressure alert status
        @retval Dict[str, Dict[str, bool]] Nested dictionary with wheel and alert types
        @retval Alert types: "under_pressure", "over_pressure", "low_pressure", "high_pressure"
        
        @note Uses multiple threshold constants for different alert levels
        @note "under_pressure" and "over_pressure" are critical alerts
        @note "low_pressure" and "high_pressure" are warning alerts
        
        @see MIN_TIRE_PRESSURE
        @see MAX_TIRE_PRESSURE
        @see NORMAL_PRESSURE_MIN
        @see NORMAL_PRESSURE_MAX
        @see update_tire_pressure()
        """
        alerts: Dict[str, Dict[str, bool]] = {}

        tire_pressures = {
            "front_left": self.front_left_pressure,
            "front_right": self.front_right_pressure,
            "rear_left": self.rear_left_pressure,
            "rear_right": self.rear_right_pressure,
        }

        for wheel, pressure in tire_pressures.items():
            alerts[wheel] = {
                "under_pressure": pressure < self.MIN_TIRE_PRESSURE,
                "over_pressure": pressure > self.MAX_TIRE_PRESSURE,
                "low_pressure": pressure < self.NORMAL_PRESSURE_MIN,
                "high_pressure": pressure > self.NORMAL_PRESSURE_MAX,
            }

        return alerts

    def display_status(self) -> str:
        """
        @brief Display comprehensive status of all readings and active alerts.
        
        @details Generates a formatted string containing all system status information
        including tire pressures, wheel speeds, ESP alerts, and pressure alerts.
        This method provides a human-readable summary of the vehicle's current
        tire and stability status.
        
        @return Formatted string containing all system status information
        @retval str Multi-line formatted status report
        
        @note Includes visual indicators (⚠️, ✅) for better readability
        @note Shows pressure values with 1 decimal place precision
        @note Shows speed values with 1 decimal place precision
        @note Alerts are categorized by type and severity
        
        @see check_esp_alert()
        @see check_tire_pressure_alert()
        """
        status_lines = []
        status_lines.append("=" * 60)
        status_lines.append(f"Tire Pressure & Stability Monitoring System")
        status_lines.append(f"Vehicle ID: {self.vehicle_id}")
        status_lines.append("=" * 60)

        # Tire Pressure Status
        status_lines.append("\nTIRE PRESSURE STATUS:")
        tire_pressures = {
            "Front Left": self.front_left_pressure,
            "Front Right": self.front_right_pressure,
            "Rear Left": self.rear_left_pressure,
            "Rear Right": self.rear_right_pressure,
        }
        for position, pressure in tire_pressures.items():
            status_lines.append(f"{position:11}: {pressure:6.1f} PSI")

        # Wheel Speed Status
        status_lines.append("\nWHEEL SPEED STATUS:")
        for wheel, speed in self.wheel_speeds.items():
            status_lines.append(f"{wheel.replace('_', ' ').title()}: {speed:6.1f} km/h")

        # ESP Alerts
        esp_alerts = self.check_esp_alert()
        status_lines.append("\nESP STABILITY ALERTS:")
        for axle, alert in esp_alerts.items():
            status = "⚠️  SLIP DETECTED" if alert else "✅ Normal"
            status_lines.append(f"{axle.replace('_', ' ').title()}: {status}")

        # Tire Pressure Alerts
        pressure_alerts = self.check_tire_pressure_alert()
        status_lines.append("\nTIRE PRESSURE ALERTS:")
        for wheel, alerts in pressure_alerts.items():
            wheel_name = wheel.replace('_', ' ').title()
            if any(alerts.values()):
                alert_messages = []
                if alerts["under_pressure"]:
                    alert_messages.append("CRITICAL LOW")
                elif alerts["low_pressure"]:
                    alert_messages.append("Low")
                if alerts["over_pressure"]:
                    alert_messages.append("CRITICAL HIGH")
                elif alerts["high_pressure"]:
                    alert_messages.append("High")
                status_lines.append(f"{wheel_name}: ⚠️  {' & '.join(alert_messages)} Pressure")
            else:
                status_lines.append(f"{wheel_name}: ✅ Normal Pressure")

        status_lines.append("\n" + "=" * 60)
        return "\n".join(status_lines)


__all__ = [
    "TirePressureStabilityMonitor",
]
