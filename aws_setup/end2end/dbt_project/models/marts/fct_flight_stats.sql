SELECT
    f.flightId,
    f.plateNumber,
    f.origin,
    f.destination,
    f.arrivalTime,
    f.departureTime,
    f.occupiedSeats,
    f.fuelConsumption,
    a.capacity,
    a.capacity - f.occupiedSeats                                    AS emptySeats,
    ROUND((a.capacity - f.occupiedSeats) * 100.0 / a.capacity, 1)  AS emptyPct,
    a.fuel_capacity,
    ROUND(f.fuelConsumption * 100.0 / a.fuel_capacity, 1)          AS fuelPct,
    a.type                                                           AS airplaneType,
    a.ownerName,
    a.nextMaintenanceDate,
    datediff('day', current_date, CAST(a.nextMaintenanceDate AS DATE)) AS daysUntilMaintenance
FROM {{ ref('stg_flights') }} f
LEFT JOIN {{ ref('stg_airplanes') }} a ON f.plateNumber = a.plateNumber
