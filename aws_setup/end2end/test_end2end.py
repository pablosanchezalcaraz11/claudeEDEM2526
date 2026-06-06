import unittest
import sys
import os
from io import StringIO
from datetime import date
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from initial_info import airplanes, flights, passengers
from main import (
    show_object_info, flights_info, airplanes_info, passengers_info,
    register_airplane, register_flight, register_passenger,
    check_empty_seats_alert, check_maintenance_alert, check_fuel_alert,
    run_all_alerts,
)


# ── Helpers ──────────────────────────────────────────────────────────────────

def capture(fn, *args, **kwargs):
    with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
        fn(*args, **kwargs)
        return mock_stdout.getvalue()


def fresh_airplane(**overrides):
    base = {
        "plateNumber": "EC-TEST",
        "type": "Test Aircraft",
        "lastMaintenanceDate": "2025-01-01",
        "nextMaintenanceDate": "2099-01-01",
        "capacity": 10,
        "ownerId": "O-99",
        "ownerName": "Test Owner",
        "hangarId": "H-99",
        "fuel_capacity": 500,
    }
    base.update(overrides)
    return base


# ── Data integrity ────────────────────────────────────────────────────────────

class TestDataIntegrity(unittest.TestCase):

    def test_airplanes_count(self):
        self.assertEqual(len(airplanes), 2)

    def test_airplane_required_fields(self):
        required = ["plateNumber", "type", "lastMaintenanceDate", "nextMaintenanceDate",
                    "capacity", "ownerId", "ownerName", "hangarId", "fuel_capacity"]
        for a in airplanes:
            for field in required:
                self.assertIn(field, a)

    def test_flights_count(self):
        self.assertEqual(len(flights), 2)

    def test_flight_required_fields(self):
        required = ["flightId", "plateNumber", "arrivalTime", "departureTime",
                    "fuelConsumption", "occupiedSeats", "origin", "destination", "passengerIds"]
        for f in flights:
            for field in required:
                self.assertIn(field, f)

    def test_passengers_count(self):
        self.assertEqual(len(passengers), 20)

    def test_passenger_required_fields(self):
        required = ["passengerId", "name", "nationalId", "dateOfBirth"]
        for p in passengers:
            for field in required:
                self.assertIn(field, p)

    def test_flight_plates_reference_existing_airplane(self):
        plates = {a["plateNumber"] for a in airplanes}
        for f in flights:
            self.assertIn(f["plateNumber"], plates)

    def test_passenger_ids_unique(self):
        ids = [p["passengerId"] for p in passengers]
        self.assertEqual(len(ids), len(set(ids)))

    def test_flight_ids_unique(self):
        ids = [f["flightId"] for f in flights]
        self.assertEqual(len(ids), len(set(ids)))

    def test_airplane_capacity_positive(self):
        for a in airplanes:
            self.assertGreater(a["capacity"], 0)
            self.assertGreater(a["fuel_capacity"], 0)

    def test_passenger_ids_in_flights_are_tuples(self):
        for f in flights:
            for entry in f["passengerIds"]:
                self.assertIsInstance(entry, tuple)
                self.assertEqual(len(entry), 2)

    def test_passenger_statuses_valid(self):
        valid = {"Boarded", "Cancelled"}
        for f in flights:
            for _, status in f["passengerIds"]:
                self.assertIn(status, valid)


# ── Display functions ────────────────────────────────────────────────────────

class TestShowObjectInfo(unittest.TestCase):

    def test_shows_flight_ids(self):
        out = capture(show_object_info, flights)
        self.assertIn("FL-2025-001", out)
        self.assertIn("FL-2025-002", out)

    def test_shows_origins_and_destinations(self):
        out = capture(show_object_info, flights)
        for place in ("Valencia", "Paris", "Barcelona", "London"):
            self.assertIn(place, out)

    def test_passenger_ids_indented(self):
        out = capture(show_object_info, flights)
        self.assertIn("passengerIds:", out)
        self.assertIn("  - P-1001: Boarded", out)

    def test_cancelled_status_shown(self):
        out = capture(show_object_info, flights)
        self.assertIn("Cancelled", out)

    def test_separator_between_items(self):
        out = capture(show_object_info, flights)
        self.assertIn("-" * 40, out)

    def test_shows_airplane_info(self):
        out = capture(show_object_info, airplanes)
        self.assertIn("EC-XYZ1", out)
        self.assertIn("Cessna 208 Caravan", out)

    def test_shows_passenger_names(self):
        out = capture(show_object_info, passengers)
        self.assertIn("Ana García Martínez", out)

    def test_empty_list_no_output(self):
        self.assertEqual(capture(show_object_info, []), "")


class TestInfoFunctions(unittest.TestCase):

    def test_flights_info_header(self):
        out = capture(flights_info)
        self.assertIn("FLIGHTS", out)
        self.assertIn("FL-2025-001", out)

    def test_airplanes_info_header(self):
        out = capture(airplanes_info)
        self.assertIn("AIRPLANES", out)
        self.assertIn("EC-XYZ1", out)

    def test_passengers_info_header(self):
        out = capture(passengers_info)
        self.assertIn("PASSENGERS", out)
        self.assertIn("Ana García Martínez", out)


# ── Register functions ───────────────────────────────────────────────────────

class TestRegisterAirplane(unittest.TestCase):

    def setUp(self):
        # remove test airplane if leftover from a previous run
        airplanes[:] = [a for a in airplanes if a["plateNumber"] != "EC-NEW1"]

    def tearDown(self):
        airplanes[:] = [a for a in airplanes if a["plateNumber"] != "EC-NEW1"]

    def test_register_new_airplane_returns_true(self):
        result = register_airplane(
            "EC-NEW1", "Cessna 172", "2025-01-01", "2027-01-01",
            4, "O-1", "Test Club", "H-02", 200,
        )
        self.assertTrue(result)

    def test_register_new_airplane_added_to_list(self):
        register_airplane(
            "EC-NEW1", "Cessna 172", "2025-01-01", "2027-01-01",
            4, "O-1", "Test Club", "H-02", 200,
        )
        plates = [a["plateNumber"] for a in airplanes]
        self.assertIn("EC-NEW1", plates)

    def test_register_duplicate_airplane_returns_false(self):
        result = register_airplane(
            "EC-XYZ1", "Any", "2025-01-01", "2027-01-01",
            4, "O-1", "Test", "H-01", 200,
        )
        self.assertFalse(result)

    def test_register_duplicate_does_not_add(self):
        before = len(airplanes)
        register_airplane(
            "EC-XYZ1", "Any", "2025-01-01", "2027-01-01",
            4, "O-1", "Test", "H-01", 200,
        )
        self.assertEqual(len(airplanes), before)


class TestRegisterFlight(unittest.TestCase):

    def setUp(self):
        flights[:] = [f for f in flights if f["flightId"] != "FL-TEST-001"]

    def tearDown(self):
        flights[:] = [f for f in flights if f["flightId"] != "FL-TEST-001"]

    def test_register_new_flight_returns_true(self):
        result = register_flight(
            "FL-TEST-001", "EC-XYZ1",
            "2026-07-01T10:00:00", "2026-07-01T14:00:00",
            200, 5, "Madrid", "Rome",
        )
        self.assertTrue(result)

    def test_register_new_flight_added_to_list(self):
        register_flight(
            "FL-TEST-001", "EC-XYZ1",
            "2026-07-01T10:00:00", "2026-07-01T14:00:00",
            200, 5, "Madrid", "Rome",
        )
        ids = [f["flightId"] for f in flights]
        self.assertIn("FL-TEST-001", ids)

    def test_register_duplicate_flight_returns_false(self):
        result = register_flight(
            "FL-2025-001", "EC-XYZ1",
            "2026-07-01T10:00:00", "2026-07-01T14:00:00",
            200, 5, "Madrid", "Rome",
        )
        self.assertFalse(result)

    def test_register_flight_unknown_airplane_returns_false(self):
        result = register_flight(
            "FL-TEST-001", "EC-GHOST",
            "2026-07-01T10:00:00", "2026-07-01T14:00:00",
            200, 5, "Madrid", "Rome",
        )
        self.assertFalse(result)

    def test_register_flight_default_empty_passenger_list(self):
        register_flight(
            "FL-TEST-001", "EC-XYZ1",
            "2026-07-01T10:00:00", "2026-07-01T14:00:00",
            200, 5, "Madrid", "Rome",
        )
        flight = next(f for f in flights if f["flightId"] == "FL-TEST-001")
        self.assertEqual(flight["passengerIds"], [])


class TestRegisterPassenger(unittest.TestCase):

    def setUp(self):
        passengers[:] = [p for p in passengers if p["passengerId"] != "P-9999"]

    def tearDown(self):
        passengers[:] = [p for p in passengers if p["passengerId"] != "P-9999"]

    def test_register_new_passenger_returns_true(self):
        result = register_passenger("P-9999", "Test Person", "00000000Z", "2000-01-01")
        self.assertTrue(result)

    def test_register_new_passenger_added_to_list(self):
        register_passenger("P-9999", "Test Person", "00000000Z", "2000-01-01")
        ids = [p["passengerId"] for p in passengers]
        self.assertIn("P-9999", ids)

    def test_register_duplicate_passenger_returns_false(self):
        result = register_passenger("P-1001", "Any Name", "00000000Z", "2000-01-01")
        self.assertFalse(result)


# ── Alert functions ──────────────────────────────────────────────────────────

class TestEmptySeatsAlert(unittest.TestCase):

    def _airplane(self, capacity):
        return {"plateNumber": "X", "capacity": capacity, "fuel_capacity": 500}

    def _flight(self, flight_id, occupied):
        return {"flightId": flight_id, "plateNumber": "X",
                "occupiedSeats": occupied, "fuelConsumption": 10}

    def test_alert_triggered_when_empty_above_10pct(self):
        # 9 capacity, 7 occupied → 2 empty > 0.9
        result = check_empty_seats_alert(self._flight("F1", 7), self._airplane(9))
        self.assertTrue(result)

    def test_alert_not_triggered_when_full(self):
        result = check_empty_seats_alert(self._flight("F1", 9), self._airplane(9))
        self.assertFalse(result)

    def test_alert_not_triggered_when_overbooked(self):
        result = check_empty_seats_alert(self._flight("F1", 10), self._airplane(9))
        self.assertFalse(result)

    def test_alert_prints_message(self):
        out = capture(check_empty_seats_alert, self._flight("F1", 7), self._airplane(9))
        self.assertIn("ALERT", out)
        self.assertIn("empty seats", out)


class TestMaintenanceAlert(unittest.TestCase):

    def _airplane(self, next_date):
        return {"plateNumber": "EC-X", "nextMaintenanceDate": next_date}

    def test_alert_triggered_when_overdue(self):
        result = check_maintenance_alert(self._airplane("2020-01-01"))
        self.assertTrue(result)

    def test_alert_triggered_when_less_than_100_days(self):
        soon = date.today().replace(year=date.today().year)
        from datetime import timedelta
        soon = (date.today() + timedelta(days=50)).isoformat()
        result = check_maintenance_alert(self._airplane(soon))
        self.assertTrue(result)

    def test_alert_not_triggered_when_far_future(self):
        result = check_maintenance_alert(self._airplane("2099-01-01"))
        self.assertFalse(result)

    def test_alert_prints_overdue_label(self):
        out = capture(check_maintenance_alert, self._airplane("2020-01-01"))
        self.assertIn("OVERDUE", out)

    def test_ec_xyz1_triggers_alert(self):
        airplane = next(a for a in airplanes if a["plateNumber"] == "EC-XYZ1")
        result = check_maintenance_alert(airplane)
        self.assertTrue(result)

    def test_ec_abc2_does_not_trigger_alert(self):
        airplane = next(a for a in airplanes if a["plateNumber"] == "EC-ABC2")
        result = check_maintenance_alert(airplane)
        self.assertFalse(result)


class TestFuelAlert(unittest.TestCase):

    def _airplane(self, fuel_capacity):
        return {"plateNumber": "X", "capacity": 10, "fuel_capacity": fuel_capacity}

    def _flight(self, flight_id, consumption):
        return {"flightId": flight_id, "plateNumber": "X",
                "occupiedSeats": 5, "fuelConsumption": consumption}

    def test_alert_triggered_above_10pct(self):
        # 100L / 500L = 20% > 10%
        result = check_fuel_alert(self._flight("F1", 100), self._airplane(500))
        self.assertTrue(result)

    def test_alert_not_triggered_below_10pct(self):
        # 40L / 500L = 8% < 10%
        result = check_fuel_alert(self._flight("F1", 40), self._airplane(500))
        self.assertFalse(result)

    def test_alert_prints_message(self):
        out = capture(check_fuel_alert, self._flight("F1", 100), self._airplane(500))
        self.assertIn("ALERT", out)
        self.assertIn("fuel", out)

    def test_fl001_triggers_fuel_alert(self):
        flight = next(f for f in flights if f["flightId"] == "FL-2025-001")
        airplane = next(a for a in airplanes if a["plateNumber"] == flight["plateNumber"])
        self.assertTrue(check_fuel_alert(flight, airplane))

    def test_fl002_triggers_fuel_alert(self):
        flight = next(f for f in flights if f["flightId"] == "FL-2025-002")
        airplane = next(a for a in airplanes if a["plateNumber"] == flight["plateNumber"])
        self.assertTrue(check_fuel_alert(flight, airplane))


class TestRunAllAlerts(unittest.TestCase):

    def test_run_all_alerts_prints_header(self):
        out = capture(run_all_alerts)
        self.assertIn("ALERTS", out)

    def test_run_all_alerts_detects_maintenance_overdue(self):
        out = capture(run_all_alerts)
        self.assertIn("EC-XYZ1", out)

    def test_run_all_alerts_detects_fuel_issues(self):
        out = capture(run_all_alerts)
        self.assertIn("fuel", out.lower())

    def test_run_all_alerts_no_crash_on_empty_data(self):
        original_flights = flights[:]
        original_airplanes = airplanes[:]
        flights.clear()
        airplanes.clear()
        try:
            out = capture(run_all_alerts)
            self.assertIn("No alerts", out)
        finally:
            flights.extend(original_flights)
            airplanes.extend(original_airplanes)


if __name__ == "__main__":
    unittest.main(verbosity=2)
