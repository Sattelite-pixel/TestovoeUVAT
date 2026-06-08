-- SPP Management Module — PostgreSQL schema (3NF)

CREATE TYPE spp_status AS ENUM ('active', 'inactive');
CREATE TYPE calculation_status AS ENUM ('draft', 'saved', 'archived');

-- Base SPP entities (stable business keys)
CREATE TABLE spp (
    id          SERIAL PRIMARY KEY,
    code        VARCHAR(32) NOT NULL UNIQUE,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- SCD Type 2: historical versions of SPP structure
CREATE TABLE spp_versions (
    id              SERIAL PRIMARY KEY,
    spp_id          INTEGER NOT NULL REFERENCES spp(id) ON DELETE CASCADE,
    name            VARCHAR(256) NOT NULL,
    parent_spp_id   INTEGER REFERENCES spp(id) ON DELETE SET NULL,
    status          spp_status NOT NULL DEFAULT 'active',
    valid_from      DATE NOT NULL,
    valid_to        DATE,
    CONSTRAINT uq_spp_version_period UNIQUE (spp_id, valid_from),
    CONSTRAINT chk_valid_period CHECK (valid_to IS NULL OR valid_to > valid_from)
);

CREATE INDEX idx_spp_versions_dates ON spp_versions (valid_from, valid_to);
CREATE INDEX idx_spp_versions_spp ON spp_versions (spp_id);

-- Departments dictionary
CREATE TABLE departments (
    id          SERIAL PRIMARY KEY,
    code        VARCHAR(32) NOT NULL UNIQUE,
    name        VARCHAR(256) NOT NULL,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Many-to-many: departments ↔ SPP elements
CREATE TABLE spp_department_links (
    id              SERIAL PRIMARY KEY,
    spp_id          INTEGER NOT NULL REFERENCES spp(id) ON DELETE CASCADE,
    department_id   INTEGER NOT NULL REFERENCES departments(id) ON DELETE CASCADE,
    valid_from      DATE NOT NULL DEFAULT CURRENT_DATE,
    valid_to        DATE,
    CONSTRAINT uq_spp_dept UNIQUE (spp_id, department_id, valid_from)
);

CREATE INDEX idx_spp_dept_spp ON spp_department_links (spp_id);

-- Saved calculation snapshots (Redis → PostgreSQL)
CREATE TABLE calculation_snapshots (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id          VARCHAR(128) NOT NULL,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    status              calculation_status NOT NULL DEFAULT 'saved',
    spp_as_of_date      DATE NOT NULL,
    total_amount        NUMERIC(18, 2) NOT NULL,
    selected_spp_ids    INTEGER[] NOT NULL,
    distribution_mode   VARCHAR(32) NOT NULL DEFAULT 'leaves',
    snapshot            JSONB NOT NULL,
    label               VARCHAR(256)
);

CREATE INDEX idx_calc_session ON calculation_snapshots (session_id, created_at DESC);
CREATE INDEX idx_calc_status ON calculation_snapshots (status);
