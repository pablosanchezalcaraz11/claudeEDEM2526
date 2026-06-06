SELECT
    flightId,
    passengerId,
    status
FROM {{ source('raw', 'flight_passengers') }}
