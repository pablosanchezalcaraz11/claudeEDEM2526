-- Business rules for Jacinto's aerodrome, encoded as SQL

WITH empty_seats AS (
    SELECT
        flightId,
        'empty_seats'                                       AS alert_type,
        'warning'                                           AS level,
        'Flight ' || flightId || ': ' || emptySeats ||
        ' empty seats (> 10% of capacity ' || capacity || ')'  AS message
    FROM {{ ref('fct_flight_stats') }}
    WHERE emptySeats > capacity * 0.1
      AND occupiedSeats < capacity
),

fuel AS (
    SELECT
        flightId,
        'fuel'                                              AS alert_type,
        'danger'                                            AS level,
        'Flight ' || flightId || ': fuel ' || fuelConsumption ||
        'L is ' || fuelPct || '% of tank capacity'         AS message
    FROM {{ ref('fct_flight_stats') }}
    WHERE fuelPct > 10
),

maintenance AS (
    SELECT
        plateNumber                                         AS flightId,
        'maintenance'                                       AS alert_type,
        CASE WHEN daysUntilMaintenance < 0 THEN 'danger' ELSE 'warning' END  AS level,
        'Airplane ' || plateNumber || ': maintenance ' ||
        CASE
            WHEN daysUntilMaintenance < 0 THEN 'OVERDUE'
            ELSE 'in ' || daysUntilMaintenance || ' days'
        END || ' (next: ' || nextMaintenanceDate || ')'    AS message
    FROM {{ ref('fct_flight_stats') }}
    WHERE daysUntilMaintenance < 100
    GROUP BY plateNumber, daysUntilMaintenance, nextMaintenanceDate
)

SELECT * FROM empty_seats
UNION ALL
SELECT * FROM fuel
UNION ALL
SELECT * FROM maintenance
ORDER BY level DESC
