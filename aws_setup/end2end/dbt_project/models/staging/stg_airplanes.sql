SELECT
    plateNumber,
    type,
    lastMaintenanceDate,
    nextMaintenanceDate,
    capacity,
    ownerId,
    ownerName,
    hangarId,
    fuel_capacity
FROM {{ source('raw', 'airplanes') }}
