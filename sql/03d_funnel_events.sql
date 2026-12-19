-- Step 3d: every funnel event, one per row, so the closed funnel can be rebuilt in
-- pandas as an independent check on the SQL.
SELECT
  user_pseudo_id,
  (SELECT value.int_value FROM UNNEST(event_params) WHERE key = 'ga_session_id') AS ga_session_id,
  event_name,
  event_timestamp,
  ARRAY_LENGTH(items) AS items_listed  -- 0 on a view_item means a single product page
FROM `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`
WHERE _TABLE_SUFFIX BETWEEN '20201101' AND '20210131'
  AND event_name IN ('view_item', 'add_to_cart', 'begin_checkout', 'add_payment_info', 'purchase')
