SELECT
    flightId,
    plateNumber,
    arrivalTime,
    departureTime,
    fuelConsumption,
    occupiedSeats,
    origin,
    destination
FROM {{ source('raw', 'flights') }}
