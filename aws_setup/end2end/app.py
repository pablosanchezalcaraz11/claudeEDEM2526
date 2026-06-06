import os
import subprocess
from datetime import date
from flask import Flask, render_template, request, redirect, url_for, flash
from database import init_db, fetch_all, fetch_one, execute_write, get_flights_with_passengers

app = Flask(__name__)
app.secret_key = "aerodrome-secret"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DBT_DIR  = os.path.join(BASE_DIR, "dbt_project")


def run_dbt():
    result = subprocess.run(
        ["dbt", "run", "--profiles-dir", DBT_DIR, "--project-dir", DBT_DIR],
        capture_output=True, text=True, cwd=BASE_DIR,
    )
    if result.returncode != 0:
        print("[dbt] Warning: dbt run failed — using Python-based alert fallback.")
        print(result.stderr)
    else:
        print("[dbt] Models built successfully.")


def get_alerts():
    try:
        rows = fetch_all("SELECT level, message FROM dbt_aerodrome.fct_alerts ORDER BY level DESC")
        return rows
    except Exception:
        return _alerts_python()


def _alerts_python():
    alerts = []
    airplane_map = {a["plateNumber"]: a for a in fetch_all("SELECT * FROM airplanes")}
    for flight in fetch_all("SELECT * FROM flights"):
        airplane = airplane_map.get(flight["plateNumber"])
        if not airplane:
            continue
        empty = airplane["capacity"] - flight["occupiedSeats"]
        if empty > airplane["capacity"] * 0.1:
            alerts.append({"level": "warning",
                           "message": f"Flight {flight['flightId']}: {empty} empty seats (> 10% of capacity {airplane['capacity']})"})
        ratio = flight["fuelConsumption"] / airplane["fuel_capacity"]
        if ratio > 0.10:
            alerts.append({"level": "danger",
                           "message": f"Flight {flight['flightId']}: fuel {flight['fuelConsumption']}L is {ratio:.0%} of tank capacity"})
    for airplane in airplane_map.values():
        days = (date.fromisoformat(airplane["nextMaintenanceDate"]) - date.today()).days
        if days < 100:
            status = "OVERDUE" if days < 0 else f"in {days} days"
            alerts.append({"level": "danger" if days < 0 else "warning",
                           "message": f"Airplane {airplane['plateNumber']}: maintenance {status} (next: {airplane['nextMaintenanceDate']})"})
    return alerts


# ── Routes ───────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html",
                           flights=fetch_all("SELECT * FROM flights"),
                           airplanes=fetch_all("SELECT * FROM airplanes"),
                           passengers=fetch_all("SELECT * FROM passengers"),
                           alerts=get_alerts())


@app.route("/flights")
def flights_view():
    airplane_map = {a["plateNumber"]: a for a in fetch_all("SELECT * FROM airplanes")}
    return render_template("flights.html",
                           flights=get_flights_with_passengers(),
                           airplane_map=airplane_map)


@app.route("/airplanes")
def airplanes_view():
    return render_template("airplanes.html",
                           airplanes=fetch_all("SELECT * FROM airplanes"))


@app.route("/passengers")
def passengers_view():
    return render_template("passengers.html",
                           passengers=fetch_all("SELECT * FROM passengers"))


@app.route("/alerts")
def alerts_view():
    dbt_active = True
    try:
        fetch_all("SELECT 1 FROM dbt_aerodrome.fct_alerts LIMIT 1")
    except Exception:
        dbt_active = False
    return render_template("alerts.html", alerts=get_alerts(), dbt_active=dbt_active)


@app.route("/register/airplane", methods=["GET", "POST"])
def register_airplane_view():
    if request.method == "POST":
        plate = request.form["plateNumber"]
        if fetch_one("SELECT 1 FROM airplanes WHERE plateNumber = ?", [plate]):
            flash(f"Airplane {plate} already exists.", "danger")
        else:
            execute_write(
                "INSERT INTO airplanes VALUES (?,?,?,?,?,?,?,?,?)",
                [plate, request.form["type"], request.form["lastMaintenanceDate"],
                 request.form["nextMaintenanceDate"], int(request.form["capacity"]),
                 request.form["ownerId"], request.form["ownerName"],
                 request.form["hangarId"], int(request.form["fuel_capacity"])],
            )
            flash(f"Airplane {plate} registered successfully.", "success")
            return redirect(url_for("airplanes_view"))
    return render_template("register_airplane.html")


@app.route("/register/flight", methods=["GET", "POST"])
def register_flight_view():
    if request.method == "POST":
        fid   = request.form["flightId"]
        plate = request.form["plateNumber"]
        if fetch_one("SELECT 1 FROM flights WHERE flightId = ?", [fid]):
            flash(f"Flight {fid} already exists.", "danger")
        elif not fetch_one("SELECT 1 FROM airplanes WHERE plateNumber = ?", [plate]):
            flash(f"Airplane {plate} not found.", "danger")
        else:
            execute_write(
                "INSERT INTO flights VALUES (?,?,?,?,?,?,?,?)",
                [fid, plate, request.form["arrivalTime"], request.form["departureTime"],
                 int(request.form["fuelConsumption"]), int(request.form["occupiedSeats"]),
                 request.form["origin"], request.form["destination"]],
            )
            flash(f"Flight {fid} registered successfully.", "success")
            return redirect(url_for("flights_view"))
    return render_template("register_flight.html",
                           airplanes=fetch_all("SELECT * FROM airplanes"))


@app.route("/register/passenger", methods=["GET", "POST"])
def register_passenger_view():
    if request.method == "POST":
        pid = request.form["passengerId"]
        if fetch_one("SELECT 1 FROM passengers WHERE passengerId = ?", [pid]):
            flash(f"Passenger {pid} already exists.", "danger")
        else:
            execute_write(
                "INSERT INTO passengers VALUES (?,?,?,?)",
                [pid, request.form["name"], request.form["nationalId"],
                 request.form["dateOfBirth"]],
            )
            flash(f"Passenger {request.form['name']} registered successfully.", "success")
            return redirect(url_for("passengers_view"))
    return render_template("register_passenger.html")


if __name__ == "__main__":
    init_db()
    run_dbt()
    app.run(host="0.0.0.0", port=5000, debug=False)
