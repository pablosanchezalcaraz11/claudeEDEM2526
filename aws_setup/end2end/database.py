import os
import duckdb
from collections import defaultdict
from initial_info import airplanes as _airplanes, flights as _flights, passengers as _passengers

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "aerodrome.duckdb")


def get_conn():
    return duckdb.connect(DB_PATH)


def init_db():
    conn = get_conn()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS airplanes (
            plateNumber     VARCHAR PRIMARY KEY,
            type            VARCHAR,
            lastMaintenanceDate  VARCHAR,
            nextMaintenanceDate  VARCHAR,
            capacity        INTEGER,
            ownerId         VARCHAR,
            ownerName       VARCHAR,
            hangarId        VARCHAR,
            fuel_capacity   INTEGER
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS flights (
            flightId        VARCHAR PRIMARY KEY,
            plateNumber     VARCHAR,
            arrivalTime     VARCHAR,
            departureTime   VARCHAR,
            fuelConsumption INTEGER,
            occupiedSeats   INTEGER,
            origin          VARCHAR,
            destination     VARCHAR
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS flight_passengers (
            flightId    VARCHAR,
            passengerId VARCHAR,
            status      VARCHAR,
            PRIMARY KEY (flightId, passengerId)
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS passengers (
            passengerId VARCHAR PRIMARY KEY,
            name        VARCHAR,
            nationalId  VARCHAR,
            dateOfBirth VARCHAR
        )
    """)

    if conn.execute("SELECT COUNT(*) FROM airplanes").fetchone()[0] == 0:
        conn.executemany(
            "INSERT INTO airplanes VALUES (?,?,?,?,?,?,?,?,?)",
            [(a["plateNumber"], a["type"], a["lastMaintenanceDate"],
              a["nextMaintenanceDate"], a["capacity"], a["ownerId"],
              a["ownerName"], a["hangarId"], a["fuel_capacity"])
             for a in _airplanes],
        )

    if conn.execute("SELECT COUNT(*) FROM flights").fetchone()[0] == 0:
        conn.executemany(
            "INSERT INTO flights VALUES (?,?,?,?,?,?,?,?)",
            [(f["flightId"], f["plateNumber"], f["arrivalTime"],
              f["departureTime"], f["fuelConsumption"], f["occupiedSeats"],
              f["origin"], f["destination"])
             for f in _flights],
        )
        conn.executemany(
            "INSERT INTO flight_passengers VALUES (?,?,?)",
            [(f["flightId"], pid, status)
             for f in _flights for pid, status in f["passengerIds"]],
        )

    if conn.execute("SELECT COUNT(*) FROM passengers").fetchone()[0] == 0:
        conn.executemany(
            "INSERT INTO passengers VALUES (?,?,?,?)",
            [(p["passengerId"], p["name"], p["nationalId"], p["dateOfBirth"])
             for p in _passengers],
        )

    conn.close()


def fetch_all(query, params=None):
    conn = get_conn()
    result = conn.execute(query, params or [])
    columns = [d[0] for d in result.description]
    rows = [dict(zip(columns, row)) for row in result.fetchall()]
    conn.close()
    return rows


def fetch_one(query, params=None):
    conn = get_conn()
    row = conn.execute(query, params or []).fetchone()
    conn.close()
    return row


def execute_write(query, params=None):
    conn = get_conn()
    conn.execute(query, params or [])
    conn.close()


def get_flights_with_passengers():
    flights = fetch_all("SELECT * FROM flights ORDER BY flightId")
    fps = fetch_all("SELECT * FROM flight_passengers")
    fp_map = defaultdict(list)
    for fp in fps:
        fp_map[fp["flightId"]].append((fp["passengerId"], fp["status"]))
    for f in flights:
        f["passengerIds"] = fp_map.get(f["flightId"], [])
    return flights
