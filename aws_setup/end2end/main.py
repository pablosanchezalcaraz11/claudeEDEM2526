from datetime import date
from initial_info import airplanes, flights, passengers


# ── Display ──────────────────────────────────────────────────────────────────

def show_object_info(obj):
    if isinstance(obj, list):
        for item in obj:
            for key, value in item.items():
                if key == "passengerIds":
                    print(f"{key}:")
                    for passenger_id, status in value:
                        print(f"  - {passenger_id}: {status}")
                else:
                    print(f"{key}: {value}")
            print("-" * 40)


def flights_info():
    print("\n=== FLIGHTS ===")
    show_object_info(flights)


def airplanes_info():
    print("\n=== AIRPLANES ===")
    show_object_info(airplanes)


def passengers_info():
    print("\n=== PASSENGERS ===")
    show_object_info(passengers)


# ── Register ─────────────────────────────────────────────────────────────────

def register_airplane(plate_number, airplane_type, last_maintenance, next_maintenance,
                       capacity, owner_id, owner_name, hangar_id, fuel_capacity):
    if any(a["plateNumber"] == plate_number for a in airplanes):
        print(f"Airplane {plate_number} already exists.")
        return False
    airplanes.append({
        "plateNumber": plate_number,
        "type": airplane_type,
        "lastMaintenanceDate": last_maintenance,
        "nextMaintenanceDate": next_maintenance,
        "capacity": capacity,
        "ownerId": owner_id,
        "ownerName": owner_name,
        "hangarId": hangar_id,
        "fuel_capacity": fuel_capacity,
    })
    print(f"Airplane {plate_number} registered successfully.")
    return True


def register_flight(flight_id, plate_number, arrival_time, departure_time,
                    fuel_consumption, occupied_seats, origin, destination, passenger_ids=None):
    if any(f["flightId"] == flight_id for f in flights):
        print(f"Flight {flight_id} already exists.")
        return False
    if not any(a["plateNumber"] == plate_number for a in airplanes):
        print(f"Airplane {plate_number} not found.")
        return False
    flights.append({
        "flightId": flight_id,
        "plateNumber": plate_number,
        "arrivalTime": arrival_time,
        "departureTime": departure_time,
        "fuelConsumption": fuel_consumption,
        "occupiedSeats": occupied_seats,
        "origin": origin,
        "destination": destination,
        "passengerIds": passenger_ids or [],
    })
    print(f"Flight {flight_id} registered successfully.")
    return True


def register_passenger(passenger_id, name, national_id, date_of_birth):
    if any(p["passengerId"] == passenger_id for p in passengers):
        print(f"Passenger {passenger_id} already exists.")
        return False
    passengers.append({
        "passengerId": passenger_id,
        "name": name,
        "nationalId": national_id,
        "dateOfBirth": date_of_birth,
    })
    print(f"Passenger {name} registered successfully.")
    return True


# ── Alerts ───────────────────────────────────────────────────────────────────

def check_empty_seats_alert(flight, airplane):
    empty = airplane["capacity"] - flight["occupiedSeats"]
    threshold = airplane["capacity"] * 0.1
    if empty > threshold:
        print(f"[ALERT] Flight {flight['flightId']}: {empty} empty seats "
              f"(> 10% of capacity {airplane['capacity']}).")
        return True
    return False


def check_maintenance_alert(airplane):
    days_until = (date.fromisoformat(airplane["nextMaintenanceDate"]) - date.today()).days
    if days_until < 100:
        status = "OVERDUE" if days_until < 0 else f"in {days_until} days"
        print(f"[ALERT] Airplane {airplane['plateNumber']}: maintenance {status} "
              f"(next: {airplane['nextMaintenanceDate']}).")
        return True
    return False


def check_fuel_alert(flight, airplane):
    ratio = flight["fuelConsumption"] / airplane["fuel_capacity"]
    if ratio > 0.10:
        print(f"[ALERT] Flight {flight['flightId']}: fuel consumption "
              f"{flight['fuelConsumption']}L is {ratio:.0%} of tank capacity.")
        return True
    return False


def run_all_alerts():
    print("\n=== ALERTS ===")
    alerts_found = False
    airplane_map = {a["plateNumber"]: a for a in airplanes}
    for flight in flights:
        airplane = airplane_map.get(flight["plateNumber"])
        if airplane is None:
            continue
        alerts_found |= check_empty_seats_alert(flight, airplane)
        alerts_found |= check_fuel_alert(flight, airplane)
    for airplane in airplanes:
        alerts_found |= check_maintenance_alert(airplane)
    if not alerts_found:
        print("No alerts.")


# ── Menu ─────────────────────────────────────────────────────────────────────

def menu():
    options = {
        "1": ("Show flights",     flights_info),
        "2": ("Show airplanes",   airplanes_info),
        "3": ("Show passengers",  passengers_info),
        "4": ("Run alerts",       run_all_alerts),
        "5": ("Register airplane", _menu_register_airplane),
        "6": ("Register flight",   _menu_register_flight),
        "7": ("Register passenger", _menu_register_passenger),
        "0": ("Exit", None),
    }
    while True:
        print("\n=== AERODROME MANAGEMENT ===")
        for key, (label, _) in options.items():
            print(f"  {key}. {label}")
        choice = input("Select an option: ").strip()
        if choice == "0":
            print("Goodbye!")
            break
        if choice in options:
            _, action = options[choice]
            action()
        else:
            print("Invalid option.")


def _menu_register_airplane():
    print("\n-- Register Airplane --")
    plate       = input("Plate number: ").strip()
    atype       = input("Type: ").strip()
    last_maint  = input("Last maintenance date (YYYY-MM-DD): ").strip()
    next_maint  = input("Next maintenance date (YYYY-MM-DD): ").strip()
    capacity    = int(input("Capacity (seats): ").strip())
    owner_id    = input("Owner ID: ").strip()
    owner_name  = input("Owner name: ").strip()
    hangar_id   = input("Hangar ID: ").strip()
    fuel_cap    = int(input("Fuel capacity (L): ").strip())
    register_airplane(plate, atype, last_maint, next_maint,
                      capacity, owner_id, owner_name, hangar_id, fuel_cap)


def _menu_register_flight():
    print("\n-- Register Flight --")
    flight_id   = input("Flight ID: ").strip()
    plate       = input("Airplane plate number: ").strip()
    arrival     = input("Arrival time (YYYY-MM-DDTHH:MM:SS): ").strip()
    departure   = input("Departure time (YYYY-MM-DDTHH:MM:SS): ").strip()
    fuel        = int(input("Fuel consumption (L): ").strip())
    seats       = int(input("Occupied seats: ").strip())
    origin      = input("Origin: ").strip()
    destination = input("Destination: ").strip()
    register_flight(flight_id, plate, arrival, departure, fuel, seats, origin, destination)


def _menu_register_passenger():
    print("\n-- Register Passenger --")
    pid    = input("Passenger ID: ").strip()
    name   = input("Full name: ").strip()
    nid    = input("National ID: ").strip()
    dob    = input("Date of birth (YYYY-MM-DD): ").strip()
    register_passenger(pid, name, nid, dob)


if __name__ == "__main__":
    menu()
