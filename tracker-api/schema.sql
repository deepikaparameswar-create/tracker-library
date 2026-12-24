-- Day 6: PostgreSQL database schema
-- Running this file a second time will fail cleanly
-- because the tables already exist.

CREATE TABLE records (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    title VARCHAR(120) NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    owner VARCHAR(80) NOT NULL,
    category VARCHAR(20) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'new',

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT records_title_length
        CHECK (char_length(btrim(title)) BETWEEN 3 AND 120),

    CONSTRAINT records_description_length
        CHECK (char_length(description) <= 2000),

    CONSTRAINT records_owner_length
        CHECK (char_length(btrim(owner)) BETWEEN 1 AND 80),

    CONSTRAINT records_category_allowed
        CHECK (category IN ('hardware', 'software', 'access', 'other')),

    CONSTRAINT records_status_allowed
        CHECK (status IN ('new', 'in_review', 'approved', 'fulfilled', 'rejected'))
);

-- Index for common status/category filters and date sorting.
CREATE INDEX idx_records_status_category_created_at
ON records (status, category, created_at DESC);

-- Index for case-insensitive title searches.
CREATE INDEX idx_records_title_lower
ON records (lower(title));

CREATE TABLE status_events (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    record_id BIGINT NOT NULL
        REFERENCES records(id) ON DELETE CASCADE,

    old_status VARCHAR(20) NOT NULL,
    new_status VARCHAR(20) NOT NULL,

    changed_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT status_events_old_status_allowed
        CHECK (old_status IN ('new', 'in_review', 'approved', 'fulfilled', 'rejected')),

    CONSTRAINT status_events_new_status_allowed
        CHECK (new_status IN ('new', 'in_review', 'approved', 'fulfilled', 'rejected'))
);

-- Index for retrieving a record's status history.
CREATE INDEX idx_status_events_record_changed_at
ON status_events (record_id, changed_at DESC, id DESC);