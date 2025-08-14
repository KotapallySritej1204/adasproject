"""
@file views.py
@brief Django views for the tire monitoring system web interface.

@details This module provides HTTP views for the tire monitoring system, including
web pages for status display, API endpoints for telemetry ingestion, and
fleet overview functionality. It bridges the web interface with the core
monitoring logic and database persistence.

@author ADAS Project Team
@date 2024
@version 1.0
@copyright MIT License

@see adasproject/tire_monitoring_system.py
@see monitoring/models.py
@see monitoring/urls.py
"""

from __future__ import annotations

from django.http import JsonResponse, HttpRequest, HttpResponse
from django.shortcuts import render
from django.views.decorators.http import require_http_methods
import json

from adasproject.tire_monitoring_system import TirePressureStabilityMonitor
from .models import Vehicle, Telemetry


def _status_from_monitor(monitor: TirePressureStabilityMonitor, vehicle_id: str) -> dict:
    """
    @brief Build a unified status dict from the monitor instance.
    
    @details Converts the monitor's internal data structures into a format
    suitable for web templates and JSON APIs. This includes converting
    structured alerts into human-readable messages and organizing data
    for consistent presentation.
    
    @param[in] monitor TirePressureStabilityMonitor instance with current readings
    @param[in] vehicle_id String identifier for the vehicle
    
    @return Dictionary containing formatted status information
    @retval dict Keys: vehicle_id, pressures, wheel_speeds, alerts, thresholds
    
    @note This is a private helper function for internal use
    @note Converts boolean alert structures to human-readable strings
    @note Ensures consistent data format across all views
    
    @see TirePressureStabilityMonitor
    @see status_view()
    @see api_ingest()
    @see api_latest()
    """
    pressure_alerts = monitor.check_tire_pressure_alert()
    esp_alerts = monitor.check_esp_alert()
    pressures = {
        "front_left": monitor.front_left_pressure,
        "front_right": monitor.front_right_pressure,
        "rear_left": monitor.rear_left_pressure,
        "rear_right": monitor.rear_right_pressure,
    }
    wheel_speeds = dict(monitor.wheel_speeds)
    alerts_list = []
    # Convert structured alerts to human-readable list
    if any(esp_alerts.values()):
        if esp_alerts.get("front_axle"):
            alerts_list.append("ESP alert: front axle slip detected")
        if esp_alerts.get("rear_axle"):
            alerts_list.append("ESP alert: rear axle slip detected")
        if esp_alerts.get("left_side"):
            alerts_list.append("ESP alert: left side slip detected")
        if esp_alerts.get("right_side"):
            alerts_list.append("ESP alert: right side slip detected")
    for wheel, a in pressure_alerts.items():
        if a["under_pressure"]:
            alerts_list.append(f"{wheel.replace('_',' ').title()}: under-pressure")
        elif a["low_pressure"]:
            alerts_list.append(f"{wheel.replace('_',' ').title()}: low pressure")
        if a["over_pressure"]:
            alerts_list.append(f"{wheel.replace('_',' ').title()}: over-pressure")
        elif a["high_pressure"]:
            alerts_list.append(f"{wheel.replace('_',' ').title()}: high pressure")
    return {
        "vehicle_id": vehicle_id,
        "pressures": pressures,
        "wheel_speeds": wheel_speeds,
        "alerts": alerts_list,
        "thresholds": {
            "pressure_min_psi": monitor.NORMAL_PRESSURE_MIN,
            "pressure_max_psi": monitor.NORMAL_PRESSURE_MAX,
            "slip_threshold_kmh": monitor.WHEEL_SPEED_MISMATCH_THRESHOLD,
        },
    }


def _persist_status(vehicle_id: str, status: dict) -> None:
    """
    @brief Persist a status snapshot to the database.
    
    @details Creates a new Telemetry record in the database with the current
    status information. This allows for historical tracking and analysis
    of vehicle telemetry data.
    
    @param[in] vehicle_id String identifier for the vehicle
    @param[in] status Dictionary containing status information from _status_from_monitor()
    
    @note Creates or gets the Vehicle record if it doesn't exist
    @note Extracts pressure and speed values from the status dict
    @note This is a private helper function for internal use
    
    @see Vehicle
    @see Telemetry
    @see _status_from_monitor()
    """
    vehicle_obj, _ = Vehicle.objects.get_or_create(vehicle_id=vehicle_id)
    Telemetry.objects.create(
        vehicle=vehicle_obj,
        front_left_pressure=status["pressures"]["front_left"],
        front_right_pressure=status["pressures"]["front_right"],
        rear_left_pressure=status["pressures"]["rear_left"],
        rear_right_pressure=status["pressures"]["rear_right"],
        front_left_speed=status["wheel_speeds"]["front_left"],
        front_right_speed=status["wheel_speeds"]["front_right"],
        rear_left_speed=status["wheel_speeds"]["rear_left"],
        rear_right_speed=status["wheel_speeds"]["rear_right"],
    )


def status_view(request: HttpRequest) -> HttpResponse:
    """
    @brief Render a simple status page with current readings.
    
    @details Provides the main web interface for viewing vehicle tire and
    stability status. Supports query parameters for simulating different
    conditions and can persist data to the database. The view loads
    existing vehicle data from the database and provides a dropdown for
    vehicle selection.
    
    @param[in] request HTTP request object containing query parameters
    
    @return HTTP response with rendered HTML template
    @retval HttpResponse Rendered status page or JSON response
    
    @note Query parameters:
    @note - speeds: comma-separated 4 values (fl,fr,rl,rr) for wheel speeds
    @note - pressures: comma-separated 4 values (fl,fr,rl,rr) for tire pressures
    @note - vehicle: string identifier for the vehicle
    @note - format=json: returns JSON instead of HTML
    @note - save=1: persists current status to database
    
    @see _status_from_monitor()
    @see _persist_status()
    @see TirePressureStabilityMonitor
    """
    # Build vehicle list and pick selected vehicle
    vehicle_ids = list(
        Vehicle.objects.values_list("vehicle_id", flat=True).order_by("vehicle_id")
    )
    selected_vehicle = request.GET.get("vehicle") or (vehicle_ids[0] if vehicle_ids else "DEMO-VEH-001")

    monitor = TirePressureStabilityMonitor(vehicle_id=selected_vehicle)

    speeds_param = request.GET.get("speeds")
    if speeds_param:
        parts = [p.strip() for p in speeds_param.split(",")]
        if len(parts) == 4:
            for wheel, value in zip(("front_left", "front_right", "rear_left", "rear_right"), parts):
                try:
                    monitor.update_wheel_speed(wheel, float(value))
                except ValueError:
                    pass

    pressures_param = request.GET.get("pressures")
    if pressures_param:
        parts = [p.strip() for p in pressures_param.split(",")]
        if len(parts) == 4:
            for wheel, value in zip(("front_left", "front_right", "rear_left", "rear_right"), parts):
                try:
                    monitor.update_tire_pressure(wheel, float(value))
                except ValueError:
                    pass

    # If no explicit query params provided, hydrate from latest DB telemetry
    if not speeds_param and not pressures_param:
        vehicle_obj = Vehicle.objects.filter(vehicle_id=selected_vehicle).first()
        if vehicle_obj:
            latest = vehicle_obj.telemetries.first()
            if latest:
                try:
                    # Pressures
                    monitor.update_tire_pressure("front_left", float(latest.front_left_pressure))
                    monitor.update_tire_pressure("front_right", float(latest.front_right_pressure))
                    monitor.update_tire_pressure("rear_left", float(latest.rear_left_pressure))
                    monitor.update_tire_pressure("rear_right", float(latest.rear_right_pressure))
                    # Speeds
                    monitor.update_wheel_speed("front_left", float(latest.front_left_speed))
                    monitor.update_wheel_speed("front_right", float(latest.front_right_speed))
                    monitor.update_wheel_speed("rear_left", float(latest.rear_left_speed))
                    monitor.update_wheel_speed("rear_right", float(latest.rear_right_speed))
                except ValueError:
                    pass

    status = _status_from_monitor(monitor, selected_vehicle)

    if request.GET.get("format") == "json":
        return JsonResponse(status)

    # Persist snapshot if requested via ?save=1
    if request.GET.get("save") in {"1", "true", "yes"}:
        _persist_status(selected_vehicle, status)

    return render(
        request,
        "monitoring/status.html",
        context={
            "status": status,
            "vehicles": vehicle_ids,
            "selected_vehicle": selected_vehicle,
        },
    )


@require_http_methods(["POST"])
def api_ingest(request: HttpRequest) -> JsonResponse:
    """
    @brief Ingest telemetry via JSON POST.
    
    @details API endpoint for receiving telemetry data from vehicles or sensors.
    Validates the incoming JSON data, creates a monitor instance, and persists
    the data to the database. Returns the computed status including alerts.
    
    @param[in] request HTTP request object containing JSON telemetry data
    
    @return JSON response with status information
    @retval JsonResponse HTTP 201 with status data or HTTP 400 with error
    
    @note Expected JSON format:
    @code
    {
      "vehicle_id": "DEMO-1",
      "pressures": {"front_left": 31, "front_right": 32, "rear_left": 33, "rear_right": 34},
      "wheel_speeds": {"front_left": 50, "front_right": 50, "rear_left": 50, "rear_right": 61}
    }
    @endcode
    
    @exception JsonResponse 400 if JSON is invalid or data validation fails
    
    @see _status_from_monitor()
    @see _persist_status()
    @see TirePressureStabilityMonitor
    """
    try:
        data = json.loads(request.body.decode("utf-8"))
    except Exception:  # pragma: no cover - defensive
        return JsonResponse({"error": "invalid JSON"}, status=400)

    vehicle_id = data.get("vehicle_id") or "DEMO-VEH-001"
    pressures = data.get("pressures") or {}
    speeds = data.get("wheel_speeds") or {}

    monitor = TirePressureStabilityMonitor(vehicle_id=vehicle_id)
    # apply pressures
    for wheel, val in pressures.items():
        try:
            monitor.update_tire_pressure(wheel, float(val))
        except Exception:
            return JsonResponse({"error": f"invalid pressure for {wheel}"}, status=400)
    # apply speeds
    for wheel, val in speeds.items():
        try:
            monitor.update_wheel_speed(wheel, float(val))
        except Exception:
            return JsonResponse({"error": f"invalid speed for {wheel}"}, status=400)

    status = _status_from_monitor(monitor, vehicle_id)
    _persist_status(vehicle_id, status)

    return JsonResponse(status, status=201)


@require_http_methods(["GET"])
def api_latest(request: HttpRequest) -> JsonResponse:
    """
    @brief Fetch the latest telemetry and computed alerts for a vehicle.
    
    @details API endpoint for retrieving the most recent telemetry data for a
    specific vehicle. Loads the latest database record and computes current
    alerts based on the stored readings.
    
    @param[in] request HTTP request object with vehicle query parameter
    
    @return JSON response with latest status information
    @retval JsonResponse HTTP 200 with status data or HTTP 404 if no data exists
    
    @note Query parameter: ?vehicle=ID (defaults to "DEMO-VEH-001")
    @note Returns 404 if no telemetry records exist for the vehicle
    @note Includes created_at timestamp from the database record
    
    @see _status_from_monitor()
    @see Vehicle
    @see Telemetry
    @see TirePressureStabilityMonitor
    """
    vehicle_id = request.GET.get("vehicle") or "DEMO-VEH-001"
    vehicle_obj, _ = Vehicle.objects.get_or_create(vehicle_id=vehicle_id)
    latest = vehicle_obj.telemetries.first()
    if not latest:
        return JsonResponse({"error": "no telemetry yet"}, status=404)

    monitor = TirePressureStabilityMonitor(
        vehicle_id=vehicle_id,
        front_left_pressure=latest.front_left_pressure,
        front_right_pressure=latest.front_right_pressure,
        rear_left_pressure=latest.rear_left_pressure,
        rear_right_pressure=latest.rear_right_pressure,
    )
    monitor.update_wheel_speed("front_left", latest.front_left_speed)
    monitor.update_wheel_speed("front_right", latest.front_right_speed)
    monitor.update_wheel_speed("rear_left", latest.rear_left_speed)
    monitor.update_wheel_speed("rear_right", latest.rear_right_speed)

    status = _status_from_monitor(monitor, vehicle_id)
    status["created_at"] = latest.created_at.isoformat()
    return JsonResponse(status)


@require_http_methods(["GET"])
def vehicles_overview(request: HttpRequest) -> JsonResponse:
    """
    @brief Show latest snapshot for all vehicles.
    
    @details Provides a fleet overview page showing the latest status for all
    vehicles in the system. Loads the most recent telemetry record for each
    vehicle and computes current alerts.
    
    @param[in] request HTTP request object
    
    @return HTTP response with fleet overview
    @retval HttpResponse Rendered overview page or JSON response
    
    @note Supports ?format=json to return the list as JSON
    @note Skips vehicles that have no telemetry records
    @note Orders vehicles by vehicle_id for consistent display
    
    @see _status_from_monitor()
    @see Vehicle
    @see Telemetry
    @see TirePressureStabilityMonitor
    """
    fleet_statuses = []
    for v in Vehicle.objects.all().order_by("vehicle_id"):
        latest = v.telemetries.first()
        if not latest:
            continue
        monitor = TirePressureStabilityMonitor(
            vehicle_id=v.vehicle_id,
            front_left_pressure=latest.front_left_pressure,
            front_right_pressure=latest.front_right_pressure,
            rear_left_pressure=latest.rear_left_pressure,
            rear_right_pressure=latest.rear_right_pressure,
        )
        monitor.update_wheel_speed("front_left", latest.front_left_speed)
        monitor.update_wheel_speed("front_right", latest.front_right_speed)
        monitor.update_wheel_speed("rear_left", latest.rear_left_speed)
        monitor.update_wheel_speed("rear_right", latest.rear_right_speed)
        status = _status_from_monitor(monitor, v.vehicle_id)
        status["created_at"] = latest.created_at.isoformat()
        fleet_statuses.append(status)

    if request.GET.get("format") == "json":
        return JsonResponse({"vehicles": fleet_statuses})

    return render(
        request,
        "monitoring/overview.html",
        context={"fleet": fleet_statuses},
    )


