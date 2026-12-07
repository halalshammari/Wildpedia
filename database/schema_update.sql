ALTER TABLE species
ADD CONSTRAINT chk_conservation_status
CHECK (
    conservation_status IN (
        'Least Concern',
        'Near Threatened',
        'Vulnerable',
        'Endangered',
        'Critically Endangered',
        'Extinct in the Wild',
        'Extinct',
        'Data Deficient',
        'Not Evaluated',
        'Not applicable',
        'Pending verification',
        'Varies by species'
    )
);