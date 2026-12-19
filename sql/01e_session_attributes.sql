-- Step 1e: sessions by device, country and source, to see how much is scrambled.
WITH events AS (
  SELECT
    user_pseudo_id,
    (SELECT value.int_value FROM UNNEST(event_params) WHERE key = 'ga_session_id') AS ga_session_id,
    event_timestamp,
    device.category       AS device,
    geo.country           AS country,
    traffic_source.source AS first_touch_source,
    traffic_source.medium AS first_touch_medium,
    (SELECT value.string_value FROM UNNEST(event_params) WHERE key = 'source') AS event_source,
    (SELECT value.string_value FROM UNNEST(event_params) WHERE key = 'medium') AS event_medium
  FROM `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`
  WHERE _TABLE_SUFFIX BETWEEN '20201101' AND '20210131'
),
sessions AS (
  SELECT
    user_pseudo_id,
    ga_session_id,
    -- The first value seen in the session, in time order, skipping blanks (NULL).
    ARRAY_AGG(device             IGNORE NULLS ORDER BY event_timestamp LIMIT 1)[SAFE_OFFSET(0)] AS device,
    ARRAY_AGG(country            IGNORE NULLS ORDER BY event_timestamp LIMIT 1)[SAFE_OFFSET(0)] AS country,
    ARRAY_AGG(first_touch_source IGNORE NULLS ORDER BY event_timestamp LIMIT 1)[SAFE_OFFSET(0)] AS first_touch_source,
    ARRAY_AGG(first_touch_medium IGNORE NULLS ORDER BY event_timestamp LIMIT 1)[SAFE_OFFSET(0)] AS first_touch_medium,
    ARRAY_AGG(event_source       IGNORE NULLS ORDER BY event_timestamp LIMIT 1)[SAFE_OFFSET(0)] AS session_source,
    ARRAY_AGG(event_medium       IGNORE NULLS ORDER BY event_timestamp LIMIT 1)[SAFE_OFFSET(0)] AS session_medium
  FROM events
  WHERE user_pseudo_id IS NOT NULL AND ga_session_id IS NOT NULL
  GROUP BY user_pseudo_id, ga_session_id
)
SELECT
  device, country, first_touch_source, first_touch_medium, session_source, session_medium,
  COUNT(*) AS sessions
FROM sessions
GROUP BY ALL
ORDER BY sessions DESC
