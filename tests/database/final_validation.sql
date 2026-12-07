SELECT
    COUNT(*) AS total_animals,
    COUNT(DISTINCT common_name) AS unique_animals,
    COUNT(*) FILTER (
        WHERE risk_level = 'Low'
    ) AS low_risk,
    COUNT(*) FILTER (
        WHERE risk_level = 'Moderate'
    ) AS moderate_risk,
    COUNT(*) FILTER (
        WHERE risk_level = 'High'
    ) AS high_risk,
    COUNT(*) FILTER (
        WHERE is_hazardous = TRUE
    ) AS hazardous_animals
FROM species;

SELECT conservation_status, COUNT(*) AS total
FROM species
GROUP BY conservation_status
ORDER BY conservation_status;