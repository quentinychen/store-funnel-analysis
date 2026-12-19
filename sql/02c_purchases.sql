-- Step 2c: one row per purchase event, with its revenue and the sum of its items.
SELECT
  user_pseudo_id,
  (SELECT value.int_value FROM UNNEST(event_params) WHERE key = 'ga_session_id') AS ga_session_id,
  PARSE_DATE('%Y%m%d', event_date)     AS day,
  event_timestamp,
  ecommerce.transaction_id             AS transaction_id,
  ecommerce.purchase_revenue_in_usd    AS revenue_usd,
  ecommerce.tax_value_in_usd           AS tax_usd,
  ecommerce.shipping_value_in_usd      AS shipping_usd,
  ecommerce.total_item_quantity        AS total_item_quantity,
  ARRAY_LENGTH(items)                  AS item_rows,
  (SELECT SUM(item_revenue_in_usd)     FROM UNNEST(items)) AS items_revenue_usd,
  (SELECT SUM(price_in_usd * quantity) FROM UNNEST(items)) AS items_price_x_qty_usd,
  (SELECT COUNTIF(price_in_usd IS NULL OR quantity IS NULL) FROM UNNEST(items)) AS items_missing_price_or_qty
FROM `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`
WHERE _TABLE_SUFFIX BETWEEN '20201101' AND '20210131'
  AND event_name = 'purchase'
ORDER BY event_timestamp
