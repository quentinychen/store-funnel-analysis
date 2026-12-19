-- Step 3a: OPEN funnel. A session counts at a step if it did that step at any
-- point, in any order, whether or not it did the steps before.
WITH sessions AS (
  SELECT
    user_pseudo_id,
    (SELECT value.int_value FROM UNNEST(event_params) WHERE key = 'ga_session_id') AS ga_session_id,
    PARSE_DATE('%Y%m%d', MIN(event_date))       AS session_date,
    COUNTIF(event_name = 'view_item') > 0        AS viewed,
    COUNTIF(event_name = 'add_to_cart') > 0      AS carted,
    COUNTIF(event_name = 'begin_checkout') > 0   AS checked_out,
    COUNTIF(event_name = 'add_payment_info') > 0 AS paid,
    COUNTIF(event_name = 'purchase') > 0         AS purchased
  FROM `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`
  WHERE _TABLE_SUFFIX BETWEEN '20201101' AND '20210131'
  GROUP BY user_pseudo_id, ga_session_id
),
windows AS (
  -- Cart tracking only became reliable on Nov 26, so report both date ranges.
  SELECT 'full' AS date_window, DATE '2020-11-01' AS start_date
  UNION ALL
  SELECT 'clean', DATE '2020-11-26'
)
SELECT
  date_window,
  COUNT(*)             AS all_sessions,
  COUNTIF(viewed)      AS view_item,
  COUNTIF(carted)      AS add_to_cart,
  COUNTIF(checked_out) AS begin_checkout,
  COUNTIF(paid)        AS add_payment_info,
  COUNTIF(purchased)   AS purchase
FROM windows
JOIN sessions ON session_date >= start_date
GROUP BY date_window
ORDER BY date_window
