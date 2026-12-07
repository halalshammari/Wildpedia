
BEGIN;

UPDATE species
SET conservation_status = 'Least Concern'
WHERE common_name IN ('boar', 'coyote', 'goldfish');

UPDATE species
SET conservation_status = 'Endangered'
WHERE common_name = 'chimpanzee';

UPDATE species
SET conservation_status = 'Vulnerable'
WHERE common_name IN ('koala', 'leopard', 'lion');

COMMIT;

SELECT conservation_status, COUNT(*) AS total
FROM species
GROUP BY conservation_status
ORDER BY conservation_status;
