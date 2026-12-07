-- Test 1: Search by animal name
SELECT common_name, scientific_name, habitat, risk_level
FROM species
WHERE common_name ILIKE '%bear%';

-- Test 2: Filter by risk level
SELECT common_name, risk_level
FROM species
WHERE risk_level = 'High'
ORDER BY common_name;

-- Test 3: Retrieve hazardous animals
SELECT common_name, risk_level, first_aid_guidance
FROM species
WHERE is_hazardous = TRUE;

-- Test 4: Check missing safety guidance
SELECT common_name
FROM species
WHERE is_hazardous = TRUE
AND (
    first_aid_guidance IS NULL
    OR TRIM(first_aid_guidance) = ''
);