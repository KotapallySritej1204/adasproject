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

    # New
    def test_over_pressure_rejected_on_update(self):
        monitor = TirePressureStabilityMonitor(vehicle_id="TEST")
        with self.assertRaises(ValueError):
            monitor.update_tire_pressure("rear_right", 51.0)

    # New
    def test_all_pressures_normal_no_alerts(self):
        monitor = TirePressureStabilityMonitor(vehicle_id="TEST")
        for wheel in ("front_left", "front_right", "rear_left", "rear_right"):
            monitor.update_tire_pressure(wheel, 32.0)
        alerts = monitor.check_tire_pressure_alert()
        for wheel_alerts in alerts.values():
            self.assertFalse(any(wheel_alerts.values()))

    # New
    def test_low_pressure_warning_but_not_under(self):
        monitor = TirePressureStabilityMonitor(vehicle_id="TEST")
        monitor.update_tire_pressure("front_left", 25.0)
        alerts = monitor.check_tire_pressure_alert()
        self.assertFalse(alerts["front_left"]["under_pressure"])  # >= 20
        self.assertTrue(alerts["front_left"]["low_pressure"])     # < 28

    def test_pressure_thresholds(self):
        monitor = TirePressureStabilityMonitor(vehicle_id="TEST")
        # Exactly at under_pressure threshold
        monitor.update_tire_pressure("front_left", 20.0)
        # Exactly at low_pressure threshold
        monitor.update_tire_pressure("front_right", 28.0)
        # Exactly at high_pressure threshold
        monitor.update_tire_pressure("rear_left", 45.0)
        # Exactly at max allowed
        monitor.update_tire_pressure("rear_right", 50.0)
        alerts = monitor.check_tire_pressure_alert()
        self.assertFalse(alerts["front_left"]["under_pressure"])
        self.assertFalse(alerts["front_right"]["low_pressure"])
        self.assertTrue(alerts["rear_left"]["high_pressure"])
        self.assertTrue(alerts["rear_right"]["high_pressure"])

    def test_all_wheels_under_pressure(self):
        monitor = TirePressureStabilityMonitor(vehicle_id="TEST")
        for wheel in ("front_left", "front_right", "rear_left", "rear_right"):
            monitor.update_tire_pressure(wheel, 10.0)
        alerts = monitor.check_tire_pressure_alert()
        for wheel_alerts in alerts.values():
            self.assertTrue(wheel_alerts["under_pressure"])

    def test_update_same_wheel_pressure_multiple_times(self):
        monitor = TirePressureStabilityMonitor(vehicle_id="TEST")
        monitor.update_tire_pressure("front_left", 32.0)
        monitor.update_tire_pressure("front_left", 10.0)
        alerts = monitor.check_tire_pressure_alert()
        self.assertTrue(alerts["front_left"]["under_pressure"])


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

    # New
    def test_speed_exceeds_max_rejected_on_update(self):
        monitor = TirePressureStabilityMonitor(vehicle_id="TEST")
        with self.assertRaises(ValueError):
            monitor.update_wheel_speed("rear_right", 250.0)

    # New
    def test_side_slip_detection_left(self):
        monitor = TirePressureStabilityMonitor(vehicle_id="TEST")
        monitor.update_wheel_speed("front_left", 60)
        monitor.update_wheel_speed("rear_left", 68)  # 8 km/h diff -> left side slip
        monitor.update_wheel_speed("front_right", 60)
        monitor.update_wheel_speed("rear_right", 60)
        alerts = monitor.check_esp_alert()
        self.assertTrue(alerts["left_side"])  # slip on left

    # New
    def test_no_alerts_when_all_speeds_equal(self):
        monitor = TirePressureStabilityMonitor(vehicle_id="TEST")
        for wheel in ("front_left", "front_right", "rear_left", "rear_right"):
            monitor.update_wheel_speed(wheel, 60.0)
        alerts = monitor.check_esp_alert()
        self.assertFalse(any(alerts.values()))

    def test_slip_threshold_no_alert(self):
        monitor = TirePressureStabilityMonitor(vehicle_id="TEST")
        monitor.update_wheel_speed("front_left", 50)
        monitor.update_wheel_speed("front_right", 55)  # exactly at threshold
        alerts = monitor.check_esp_alert()
        self.assertFalse(alerts["front_axle"])

    def test_right_side_slip_detection(self):
        monitor = TirePressureStabilityMonitor(vehicle_id="TEST")
        monitor.update_wheel_speed("front_right", 60)
        monitor.update_wheel_speed("rear_right", 68)  # 8 km/h diff -> right side slip
        monitor.update_wheel_speed("front_left", 60)
        monitor.update_wheel_speed("rear_left", 60)
        alerts = monitor.check_esp_alert()
        self.assertTrue(alerts["right_side"])

    def test_both_axles_slip(self):
        monitor = TirePressureStabilityMonitor(vehicle_id="TEST")
        monitor.update_wheel_speed("front_left", 50)
        monitor.update_wheel_speed("front_right", 60)  # front axle diff = 10
        monitor.update_wheel_speed("rear_left", 70)
        monitor.update_wheel_speed("rear_right", 80)   # rear axle diff = 10
        alerts = monitor.check_esp_alert()
        self.assertTrue(alerts["front_axle"])
        self.assertTrue(alerts["rear_axle"])

    def test_update_same_wheel_speed_multiple_times(self):
        monitor = TirePressureStabilityMonitor(vehicle_id="TEST")
        monitor.update_wheel_speed("front_left", 60)
        monitor.update_wheel_speed("front_left", 100)
        monitor.update_wheel_speed("front_right", 60)
        monitor.update_wheel_speed("rear_left", 60)
        monitor.update_wheel_speed("rear_right", 60)
        alerts = monitor.check_esp_alert()
        self.assertTrue(any(alerts.values()))


