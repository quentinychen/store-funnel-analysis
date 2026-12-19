-- Step 1c: build the session key, and measure the two traps around it.
WITH events AS (
  SELECT
    user_pseudo_id,
    -- event_params is a list inside the row. This pulls one value out of it.
    (SELECT value.int_value FROM UNNEST(event_params) WHERE key = 'ga_session_id') AS ga_session_id,
    event_date,
    event_timestamp
  FROM `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`
  WHERE _TABLE_SUFFIX BETWEEN '20201101' AND '20210131'
),
sessions AS (
  -- One row per session, built across ALL days and not day by day.
  SELECT
    user_pseudo_id,
    ga_session_id,
    COUNT(DISTINCT event_date) AS days_touched,
    (MAX(event_timestamp) - MIN(event_timestamp)) / 1e6 / 3600 AS hours_long
  FROM events
  WHERE user_pseudo_id IS NOT NULL AND ga_session_id IS NOT NULL
  GROUP BY user_pseudo_id, ga_session_id
)
SELECT
  (SELECT COUNT(*) FROM events)                                  AS events,
  (SELECT COUNTIF(user_pseudo_id IS NULL) FROM events)           AS events_without_user,
  (SELECT COUNTIF(ga_session_id IS NULL) FROM events)            AS events_without_session_id,
  (SELECT COUNT(DISTINCT user_pseudo_id) FROM events)            AS users,
  COUNT(*)                                                       AS sessions,
  -- Trap 1: the count you would get from the session number on its own.
  COUNT(DISTINCT ga_session_id)                                  AS distinct_ga_session_id_alone,
  -- Trap 2: the count you would get by adding up daily session counts.
  SUM(days_touched)                                              AS sessions_if_counted_per_day,
  COUNTIF(days_touched > 1)                                      AS sessions_crossing_midnight,
  MAX(days_touched)                                              AS max_days_touched,
  MAX(hours_long)                                                AS longest_session_hours
FROM sessions
