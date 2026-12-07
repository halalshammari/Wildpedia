
BEGIN;

-- Wildpedia Database Schema
-- Based on SDD Final - Section 6

-- 1. Users Table
CREATE TABLE users (
    user_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    failed_attempts INTEGER NOT NULL DEFAULT 0
        CHECK (failed_attempts >= 0),
    locked_until TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 2. Species Table
CREATE TABLE species (
    species_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    common_name VARCHAR(100) NOT NULL UNIQUE,
    scientific_name VARCHAR(150) NOT NULL UNIQUE,
    taxonomy_class VARCHAR(60) NOT NULL,
    taxonomy_order VARCHAR(60) NOT NULL,
    taxonomy_family VARCHAR(60) NOT NULL,
    habitat VARCHAR(100) NOT NULL,
    diet VARCHAR(100) NOT NULL,
    behavior TEXT NOT NULL,
    conservation_status VARCHAR(30) NOT NULL,
    risk_level VARCHAR(10) NOT NULL
        CHECK (risk_level IN ('Low', 'Moderate', 'High')),
    is_hazardous BOOLEAN NOT NULL DEFAULT FALSE,
    first_aid_guidance TEXT,
    
    CHECK (
        NOT is_hazardous
        OR first_aid_guidance IS NOT NULL
    )
);

-- 3. Sessions Table
CREATE TABLE sessions (
    session_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    token_id VARCHAR(64) NOT NULL UNIQUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    last_activity_at TIMESTAMPTZ NOT NULL,
    expires_at TIMESTAMPTZ NOT NULL,
    is_revoked BOOLEAN NOT NULL DEFAULT FALSE,

    FOREIGN KEY (user_id)
        REFERENCES users(user_id)
        ON DELETE CASCADE
);

-- 4. Favorites Table
CREATE TABLE favorites (
    favorite_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    species_id UUID NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    UNIQUE (user_id, species_id),

    FOREIGN KEY (user_id)
        REFERENCES users(user_id)
        ON DELETE CASCADE,

    FOREIGN KEY (species_id)
        REFERENCES species(species_id)
        ON DELETE RESTRICT
);

-- 5. Scan History Table
CREATE TABLE scan_history (
    scan_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    species_id UUID,
    image_ref VARCHAR(255) NOT NULL,
    confidence NUMERIC(5,4)
        CHECK (confidence BETWEEN 0 AND 1),
    status VARCHAR(20) NOT NULL
        CHECK (status IN ('recognized', 'low_confidence')),
    scanned_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    FOREIGN KEY (user_id)
        REFERENCES users(user_id)
        ON DELETE CASCADE,

    FOREIGN KEY (species_id)
        REFERENCES species(species_id)
        ON DELETE RESTRICT,

    CHECK (
        (status = 'recognized' AND species_id IS NOT NULL)
        OR
        (status = 'low_confidence' AND species_id IS NULL)
    )
);

-- Indexes for Search and Filtering
CREATE INDEX idx_species_name
    ON species (LOWER(common_name));

CREATE INDEX idx_species_habitat
    ON species (habitat);

CREATE INDEX idx_species_conservation
    ON species (conservation_status);

CREATE INDEX idx_species_risk
    ON species (risk_level);

CREATE INDEX idx_favorites_user
    ON favorites (user_id);

CREATE INDEX idx_history_user_date
    ON scan_history (user_id, scanned_at DESC);

COMMIT;
