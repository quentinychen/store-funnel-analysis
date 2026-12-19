-- Step 5b: products in add_to_cart events, one row per session, product and category.
-- Most cart events list a whole page of 12 products, so quantity is the clue to which
-- one was really added.
SELECT
  user_pseudo_id,
  (SELECT value.int_value FROM UNNEST(event_params) WHERE key = 'ga_session_id') AS ga_session_id,
  item.item_name,
  item.item_category,
  item.quantity IS NOT NULL AS has_quantity,
  ARRAY_LENGTH(items)       AS items_listed,
  COUNT(*)                  AS rows_seen,
  MIN(event_timestamp)      AS first_at
FROM `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`, UNNEST(items) AS item
WHERE _TABLE_SUFFIX BETWEEN '20201101' AND '20210131'
  AND event_name = 'add_to_cart'
GROUP BY ALL
