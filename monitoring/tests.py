from django.test import TestCase

from adasproject.tire_monitoring_system import TirePressureStabilityMonitor


class TireMonitorPressureTests(TestCase):
    def test_under_and_high_pressure_detection(self):
        monitor = TirePressureStabilityMonitor(vehicle_id="TEST")
        monitor.update_tire_pressure("front_left", 10)  # under_pressure
        monitor.update_tire_pressure("front_right", 45)  # high_pressure but <= MAX
        alerts = monitor.check_tire_pressure_alert()
        self.assertTrue(alerts["front_left"]["under_pressure"])  # below 20
        self.assertTrue(alerts["front_right"]["high_pressure"])  # > NORMAL max

    def test_negative_pressure_rejected(self):
        monitor = TirePressureStabilityMonitor(vehicle_id="TEST")
        with self.assertRaises(ValueError):
            monitor.update_tire_pressure("rear_left", -1)


class TireMonitorSlipTests(TestCase):
    def test_slip_alert_when_speed_range_exceeds_threshold(self):
        monitor = TirePressureStabilityMonitor(vehicle_id="TEST")
        monitor.update_wheel_speed("front_left", 50)
        monitor.update_wheel_speed("front_right", 56)  # diff > 5 -> front axle slip
        alerts = monitor.check_esp_alert()
        self.assertTrue(alerts["front_axle"])  # slip detected

    def test_no_slip_when_within_threshold(self):
        monitor = TirePressureStabilityMonitor(vehicle_id="TEST")
        base = 80
        monitor.update_wheel_speed("front_left", base)
        monitor.update_wheel_speed("front_right", base + 5)  # equals threshold -> no slip on front axle
        monitor.update_wheel_speed("rear_left", base)
        monitor.update_wheel_speed("rear_right", base + 5)  # align right side to avoid side slip
        alerts = monitor.check_esp_alert()
        self.assertFalse(any(alerts.values()))

    def test_negative_speed_rejected(self):
        monitor = TirePressureStabilityMonitor(vehicle_id="TEST")
        with self.assertRaises(ValueError):
            monitor.update_wheel_speed("front_left", -10)


