-- Day 6: SQL Queries for Tracker API
-- All input values use PostgreSQL parameters ($1, $2, etc.).

-- 1. CREATE: Insert a new record.
INSERT INTO records (title, description, owner, category)
VALUES ($1, $2, $3, $4)
RETURNING *;


-- 2. READ: Get one record by ID.
SELECT *
FROM records
WHERE id = $1;


-- 3. UPDATE: Update record fields and updated_at.
UPDATE records
SET
    title = COALESCE($2, title),
    description = COALESCE($3, description),
    owner = COALESCE($4, owner),
    category = COALESCE($5, category),
    updated_at = CURRENT_TIMESTAMP
WHERE id = $1
RETURNING *;


-- 4. TRANSITION: Change status only when the current
-- status and requested transition are valid.
-- No returned row means no change was made.
WITH current_record AS (
    SELECT id, status AS old_status
    FROM records
    WHERE id = $1
    FOR UPDATE
),
changed AS (
    UPDATE records AS r
    SET
        status = $2,
        updated_at = CURRENT_TIMESTAMP
    FROM current_record AS c
    WHERE r.id = c.id
      AND (
          (c.old_status = 'new' AND $2 = 'in_review')
          OR
          (c.old_status = 'in_review' AND $2 IN ('approved', 'rejected'))
          OR
          (c.old_status = 'approved' AND $2 = 'fulfilled')
      )
    RETURNING
        r.id,
        c.old_status,
        r.status AS new_status,
        r.updated_at
)
INSERT INTO status_events (record_id, old_status, new_status, changed_at)
SELECT id, old_status, new_status, updated_at
FROM changed
RETURNING *;


-- 5. LIST: Filter by status, category and search text.
-- strpos treats %, _, apostrophes and semicolons as literal text.
-- Sort parameter: id, -id, created_at, -created_at, title, -title.
SELECT *
FROM records
WHERE
    ($1::varchar IS NULL OR status = $1)
    AND ($2::varchar IS NULL OR category = $2)
    AND (
        $3::text IS NULL
        OR strpos(lower(title), lower($3)) > 0
        OR strpos(lower(description), lower($3)) > 0
    )
ORDER BY
    CASE WHEN $4 = 'id' THEN id END ASC,
    CASE WHEN $4 = '-id' THEN id END DESC,
    CASE WHEN $4 = 'created_at' THEN created_at END ASC,
    CASE WHEN $4 = '-created_at' THEN created_at END DESC,
    CASE WHEN $4 = 'title' THEN title END ASC,
    CASE WHEN $4 = '-title' THEN title END DESC
LIMIT $5 OFFSET $6;


-- 6. COUNT: Count records using the same filters as the list query.
SELECT COUNT(*)
FROM records
WHERE
    ($1::varchar IS NULL OR status = $1)
    AND ($2::varchar IS NULL OR category = $2)
    AND (
        $3::text IS NULL
        OR strpos(lower(title), lower($3)) > 0
        OR strpos(lower(description), lower($3)) > 0
    );


-- 7. PAGINATION: Example page selection.
-- $1 = number of records per page; $2 = offset.
SELECT *
FROM records
ORDER BY id DESC
LIMIT $1 OFFSET $2;


-- 8. STATUS HISTORY: Get all status changes for one record.
SELECT *
FROM status_events
WHERE record_id = $1
ORDER BY changed_at ASC, id ASC;


-- 9. LAST STATUS CHANGE: Show every record, including
-- records that do not have any status events.
SELECT
    r.id,
    r.title,
    r.status,
    latest.changed_at AS last_status_changed_at
FROM records AS r
LEFT JOIN (
    SELECT
        record_id,
        MAX(changed_at) AS changed_at
    FROM status_events
    GROUP BY record_id
) AS latest
    ON latest.record_id = r.id
ORDER BY r.id;