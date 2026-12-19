-- Step 1a: which events exist, how often, and over which dates?
-- COUNT(DISTINCT ...) counts each shopper once, however many events they made.
SELECT
  event_name,
  COUNT(*)                       AS events,
  COUNT(DISTINCT user_pseudo_id) AS users,
  MIN(event_date)                AS first_day,
  MAX(event_date)                AS last_day,
  COUNT(DISTINCT event_date)     AS days_seen
FROM `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`
WHERE _TABLE_SUFFIX BETWEEN '20201101' AND '20210131'
GROUP BY event_name
ORDER BY events DESC
