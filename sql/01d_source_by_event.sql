-- Step 1d: which events carry their own source and medium in event_params?
WITH events AS (
  SELECT
    event_name,
    (SELECT value.string_value FROM UNNEST(event_params) WHERE key = 'source') AS source,
    (SELECT value.string_value FROM UNNEST(event_params) WHERE key = 'medium') AS medium
  FROM `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`
  WHERE _TABLE_SUFFIX BETWEEN '20201101' AND '20210131'
)
SELECT
  event_name,
  COUNT(*)                   AS events,
  COUNTIF(source IS NOT NULL) AS events_with_source,
  COUNTIF(medium IS NOT NULL) AS events_with_medium
FROM events
GROUP BY event_name
ORDER BY events DESC
