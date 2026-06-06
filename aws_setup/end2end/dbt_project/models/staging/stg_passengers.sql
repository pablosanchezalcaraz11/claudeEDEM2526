SELECT
    passengerId,
    name,
    nationalId,
    dateOfBirth
FROM {{ source('raw', 'passengers') }}
